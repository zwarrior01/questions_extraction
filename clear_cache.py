import sqlite3
conn = sqlite3.connect('backend/questions.db')
conn.execute("DELETE FROM textbook_chunk_embeddings WHERE source_id = 'ncert_physics_ch5_laws_of_motion'")
conn.commit()
conn.close()
print("Cleared stale mock textbook embeddings")