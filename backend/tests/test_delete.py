import requests

BASE_URL = "http://127.0.0.1:5000"

def list_datasets():
    r = requests.get(f"{BASE_URL}/datasets")
    data = r.json()
    print("📋 Current datasets:")
    for d in data:
        print(f"  {d['id']} - {d['name']}")
    return data

def delete_dataset(id):
    r = requests.delete(f"{BASE_URL}/datasets/{id}")
    print(f"DELETE {id} →", r.json())

if __name__ == "__main__":
    # 1. Show current datasets
    datasets = list_datasets()

    if not datasets:
        print("⚠️ No datasets found. Generate some first!")
    else:
        # 2. Delete the first dataset
        first_id = datasets[0]["id"]
        delete_dataset(first_id)

        # 3. Show updated list
        list_datasets()
