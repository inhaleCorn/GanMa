"""Print a new VAPID key pair for production.  Run:  python -m app.push_keys"""

from app.push import generate_vapid_keys

if __name__ == "__main__":
    keys = generate_vapid_keys()
    print("Add these to your production environment variables (keep the private key secret):\n")
    print(f"VAPID_PUBLIC_KEY={keys['public_key']}")
    print(f"VAPID_PRIVATE_KEY={keys['private_key']}")