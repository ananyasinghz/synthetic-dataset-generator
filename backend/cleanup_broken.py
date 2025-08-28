from database.db import SessionLocal, Dataset

def cleanup():
    session = SessionLocal()
    try:
        # Find all broken rows (content starting with "Error:")
        broken = session.query(Dataset).filter(Dataset.content.like("Error:%")).all()
        print(f"Found {len(broken)} broken datasets")

        for d in broken:
            session.delete(d)

        session.commit()
        print("✅ Cleanup complete!")
    finally:
        session.close()

if __name__ == "__main__":
    cleanup()
