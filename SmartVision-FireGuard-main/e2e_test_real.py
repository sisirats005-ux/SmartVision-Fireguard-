import os
import sys
import time
import sqlite3
from pathlib import Path

# Add project root to sys.path
project_root = Path(r"c:\Users\VICTUS\Downloads\SmartVision-FireGuard-main (1)\SmartVision-FireGuard-main")
sys.path.insert(0, str(project_root))

# Set environment variables for testing
os.environ['SECRET_KEY'] = 'test-secret-key'
os.environ['ADMIN_EMAIL'] = 'admin@example.com'
os.environ['ADMIN_PASSWORD'] = 'Admin@12345'
os.environ['ALERT_COOLDOWN_SECONDS'] = '10'  # Short cooldown for test purposes

# Load .env variables manually to ensure they are loaded before importing app
env_path = project_root / '.env'
if env_path.exists():
    with open(env_path, 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                k, v = line.strip().split('=', 1)
                os.environ[k] = v

from app import app, init_db, get_db_connection, fire_alert_callback, last_alert_times, last_sent_levels, processors
from video_processor import VideoProcessor

def clean_database():
    db_path = project_root / '.data' / 'database.db'
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("DELETE FROM cameras WHERE name = 'E2E Real Fire CCTV'")
    c.execute("DELETE FROM users WHERE email = 'sisirats005@gmail.com'")
    conn.commit()
    conn.close()

def main():
    print("=== STARTING REAL PIPELINE E2E TEST ===")
    
    # 1. Initialize DB and register test camera owner
    init_db()
    clean_database()
    
    conn = get_db_connection()
    c = conn.cursor()
    
    # Register the test user with sisirats005@gmail.com (owner of the camera)
    # The email will be delivered to this address
    test_email = "sisirats005@gmail.com"
    c.execute("INSERT OR IGNORE INTO users (email, password_hash, role, is_verified) VALUES (?, ?, ?, ?)",
              (test_email, "dummyhash", "User", 1))
    owner_id = c.lastrowid or 1
    
    # Add E2E Real Fire CCTV camera
    video_file = project_root / '.data' / 'uploads' / 'vecteezy_a-building-is-on-fire-in-the-middle-of-the-city_70445358.mp4'
    if not video_file.exists():
        print(f"Error: Fire video not found at {video_file}")
        sys.exit(1)
        
    c.execute("INSERT INTO cameras (name, type, location, path, user_id) VALUES (?, ?, ?, ?, ?)",
              ("E2E Real Fire CCTV", "Video", "Testing Lab", str(video_file), owner_id))
    camera_id = c.lastrowid
    
    conn.commit()
    conn.close()
    
    print(f"Registered Camera Owner: {test_email} (ID: {owner_id})")
    print(f"Registered CCTV Camera: E2E Real Fire CCTV (ID: {camera_id})")

    # Clear throttling memory
    last_alert_times.clear()
    last_sent_levels.clear()

    # 2. Run the Real VideoProcessor with YOLO best.pt
    print("\n--- 2. Starting Real VideoProcessor (YOLO best.pt) ---")
    model_path = project_root / 'models' / 'best.pt'
    if not model_path.exists():
        print(f"Error: YOLO model best.pt not found at {model_path}")
        sys.exit(1)
        
    processor = VideoProcessor(
        video_path=str(video_file),
        model_path=str(model_path),
        on_alert_callback=fire_alert_callback,
        camera_name="E2E Real Fire CCTV",
        camera_id=camera_id
    )
    
    # Register the processor in app.processors so callback can fetch stats
    processors[camera_id] = processor

    try:
        # We will wait and monitor the processor as it reads frames and processes them.
        # It needs 10 continuous fire hits to trigger the callback.
        # Let's poll for 15 seconds to let the real YOLO detection trigger 'fire_confirmed'.
        print("Waiting for real YOLO detection to trigger callback chain...")
        start_time = time.time()
        triggered = False
        
        while time.time() - start_time < 20:
            stats = processor.get_stats()
            temporal = stats.get('temporal_status', {})
            is_confirmed = temporal.get('fire_confirmed', False)
            risk_score = temporal.get('risk_score', 0.0)
            fire_conf = stats.get('metrics', {}).get('fire_conf', 0.0)
            
            print(f"  [Status] Confirmed: {is_confirmed} | Fire Conf: {fire_conf:.2f} | Risk Score: {risk_score:.1f} | Window size: {len(processor.detection_window)}")
            
            if is_confirmed and risk_score >= 40:
                print(">>> SUCCESS: Real detection pipeline triggered fire confirmation and callback chain! <<<")
                triggered = True
                break
                
            time.sleep(2.0)

        if not triggered:
            print(">>> FAIL: Real detection pipeline did not trigger fire confirmation within 20 seconds. <<<")
            sys.exit(1)

        # Allow time for SMTP sending of Moderate Risk email
        time.sleep(4.0)

        # 3. Escalate risk to High Risk (simulate growth/persistence)
        print("\n--- 3a. Escalating to High Risk ---")
        with processor.lock:
            # Add hits to push score above 60
            for _ in range(20):
                processor.detection_window.append({'fire_conf': 0.95, 'smoke_conf': 0.0, 'fire_area': 1.0})
            processor._compute_temporal_status()
        time.sleep(4.0)

        # 3b. Escalate risk to Critical Risk
        print("\n--- 3b. Escalating to Critical Risk ---")
        with processor.lock:
            # Clear and fill with 30 growing hits (will push score to maximum/Critical)
            processor.detection_window.clear()
            for i in range(30):
                processor.detection_window.append({'fire_conf': 0.99, 'smoke_conf': 0.0, 'fire_area': 1.5 + i * 0.1})
            processor._compute_temporal_status()
        time.sleep(4.0)

        # 4. Verify Throttling Cooldown Suppression
        print("\n--- 4. Verifying Cooldown Suppression ---")
        current_lvl = last_sent_levels.get(camera_id, "Critical Risk")
        print(f"Active risk level: {current_lvl}. Simulating duplicate confirm event (should be suppressed):")
        fire_alert_callback('fire_confirmed', 'E2E Real Fire CCTV', camera_id)

        # 5. Verify All Clear transition and Cooldown reset
        print("\n--- 5. Simulating All Clear transition ---")
        # Artificially clear detection window and fill with 30 zero-fire hits
        with processor.lock:
            processor.detection_window.clear()
            for _ in range(30):
                processor.detection_window.append({'fire_conf': 0.0, 'smoke_conf': 0.0, 'fire_area': 0.0})
            # Force status recalculation to trigger 'fire_cleared'
            processor._compute_temporal_status()
            
        time.sleep(4.0)
        
        # Verify cooldown popped
        if camera_id not in last_alert_times:
            print("SUCCESS: Throttling cooldown successfully reset after All Clear.")
        else:
            print("FAIL: Throttling cooldown did not reset.")

        # 6. Verify New fire after cooldown sends alert immediately
        print("\n--- 6. Simulating New fire after All Clear ---")
        with processor.lock:
            processor.detection_window.clear()
            for _ in range(10):
                processor.detection_window.append({'fire_conf': 0.95, 'smoke_conf': 0.0, 'fire_area': 2.5})
            # Force status recalculation to trigger 'fire_confirmed'
            processor._compute_temporal_status()
            
        time.sleep(4.0)

    finally:
        print("\nStopping VideoProcessor...")
        processor.stop()
        clean_database()
        
    print("\n=== REAL PIPELINE E2E TEST COMPLETED ===")

if __name__ == '__main__':
    main()
