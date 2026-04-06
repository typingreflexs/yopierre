import requests
import json
import time

BASE_URL = "http://localhost:5000"

def generate_orbit_keys(period: str, count: int, days: int = None):
    print(f"\n=== Generating {count} ORBIT {period.upper()} keys ===")
    
    keys = []
    
    for i in range(count):
        try:
            payload = {
                "product_type": "orbit",
                "period": period
            }
            
            if days:
                payload["days"] = days
            
            response = requests.post(f"{BASE_URL}/api/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                key = data["key"]
                keys.append(key)
                print(f"  {i+1:2d}: {key}")
            else:
                print(f"  Error generating key {i+1}: {response.text}")
                
            time.sleep(0.05)  # Small delay
            
        except Exception as e:
            print(f"  Error: {e}")
    
    return keys

def save_keys_to_file(keys: dict, filename: str):
    with open(filename, 'w') as f:
        json.dump(keys, f, indent=2)
    print(f"\n✅ Keys saved to {filename}")

def main():
    print("🚀 Generating COMMERCIAL ORBIT Keys")
    print("=" * 60)
    
    all_keys = {}
    
    # Generate 20 keys for each period
    periods = [
        ("7d", 7, "7 Days"),
        ("month", 30, "30 Days"),
        ("life", None, "Lifetime")
    ]
    
    for period, days, description in periods:
        print(f"\n{'='*60}")
        print(f"ORBIT {description.upper()} KEYS")
        print(f"{'='*60}")
        
        keys = generate_orbit_keys(period, 20, days)
        all_keys[period] = keys
        
        print(f"\n✅ Generated {len(keys)} {description} keys")
    
    # Save all keys
    save_keys_to_file(all_keys, "orbit_commercial_keys.json")
    
    # Create individual files for each period
    for period, keys in all_keys.items():
        filename = f"orbit_keys_{period}.json"
        save_keys_to_file(keys, filename)
    
    # Create CSV for easy import
    with open("orbit_keys.csv", 'w') as f:
        f.write("key,period,created_at\n")
        for period, keys in all_keys.items():
            for key in keys:
                f.write(f"{key},{period},{time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    print(f"\n{'='*60}")
    print("🎉 ORBIT KEY GENERATION COMPLETE")
    print(f"{'='*60}")
    print(f"Total keys generated: {sum(len(keys) for keys in all_keys.values())}")
    print("\nFiles created:")
    print("- orbit_commercial_keys.json (all keys)")
    print("- orbit_keys_7d.json (20 keys)")
    print("- orbit_keys_month.json (20 keys)")
    print("- orbit_keys_life.json (20 keys)")
    print("- orbit_keys.csv (spreadsheet format)")
    
    print(f"\n📝 Key Format: ORBIT-{{PERIOD}}-{{12-CHAR-CODE}}")
    print("Example: ORBIT-7D-ABC123DEF456")
    
    print(f"\n🔐 Ready for commercial use!")

if __name__ == "__main__":
    try:
        # Check if API is running
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            print("✅ API is running")
            main()
        else:
            print("❌ API health check failed")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server")
        print("Please start the API first: python simple_key_api.py")
    except Exception as e:
        print(f"❌ Error: {e}")
