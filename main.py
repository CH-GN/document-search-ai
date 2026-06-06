from fastapi import FastAPI, UploadFile, File, HTTPException
from jose import jwt, JWTError
from database import conn, cursor
from auth import hash_password, verify_password, create_token, SECRET_KEY, ALGORITHM
from search import search_documents
import PyPDF2

app = FastAPI()

def get_current_user(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["sub"]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/register")
def register(username: str, password: str):
    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hash_password(password))
        )
        conn.commit()
        return {"message": "User registered"}
    except:
        raise HTTPException(status_code=400, detail="User already exists")

@app.post("/login")
def login(username: str, password: str):
    cursor.execute("SELECT password FROM users WHERE username=?", (username,))
    row = cursor.fetchone()
    if not row or not verify_password(password, row[0]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"token": create_token(username)}

@app.post("/upload")
def upload(file: UploadFile = File(...), token: str = ""):
    user = get_current_user(token)

    reader = PyPDF2.PdfReader(file.file)
    text = "".join(page.extract_text() for page in reader.pages)

    cursor.execute(
        "INSERT INTO documents (user_id, content) VALUES ((SELECT id FROM users WHERE username=?), ?)",
        (user, text)
    )
    conn.commit()
    return {"message": "Document uploaded"}

@app.get("/search")
def search(query: str, token: str = ""):
    user = get_current_user(token)

    cursor.execute(
        "SELECT content FROM documents WHERE user_id=(SELECT id FROM users WHERE username=?)",
        (user,)
    )
    docs = [row[0] for row in cursor.fetchall()]

    if not docs:
        return {"message": "No documents found"}

    result = search_documents(query, docs)
    return {"answer": result}