from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
import mysql.connector

app = FastAPI()

templates = Jinja2Templates(directory="templates")


@app.get("/")
def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"request": request}
    )


@app.post("/register")
def register(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    role: str = Form(...)
):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="civicconnect"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users(name, email, password, role)
        VALUES(%s, %s, %s, %s)
        """,
        (name, email, password, role)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return {"message": "User Registered Successfully"}


@app.get("/login")
def login_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"request": request}
    )


@app.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="civicconnect"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM users
        WHERE email=%s AND password=%s
        """,
        (email, password)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if user:

        # Admin Login
        if user[4] == "Admin":

            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="root@123",
                database="civicconnect"
            )

            cursor = conn.cursor()

            cursor.execute("SELECT * FROM complaints")

            complaints = cursor.fetchall()

            cursor.close()
            conn.close()

            return templates.TemplateResponse(
                request=request,
                name="admin.html",
                context={
                    "request": request,
                    "complaints": complaints
                }
            )

        # Citizen Login Dashboard Statistics

        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root@123",
            database="civicconnect"
        )

        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM complaints")
        total = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM complaints WHERE status='Pending'"
        )
        pending = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM complaints WHERE status='Resolved'"
        )
        resolved = cursor.fetchone()[0]

        cursor.close()
        conn.close()

        return templates.TemplateResponse(
            request=request,
            name="dashboard.html",
            context={
                "request": request,
                "user": user,
                "total": total,
                "pending": pending,
                "resolved": resolved
            }
        )

    return {"message": "Invalid Email or Password"}


@app.get("/complaint")
def complaint_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="complaint.html",
        context={"request": request}
    )


@app.post("/add-complaint")
def add_complaint(
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...)
):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="civicconnect"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO complaints
        (title, description, category, status, user_id)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (title, description, category, "Pending", 1)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return {"message": "Complaint Submitted Successfully"}


@app.get("/complaints")
def view_complaints(
    request: Request,
    search: str = ""
):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="civicconnect"
    )

    cursor = conn.cursor()

    if search:

        cursor.execute(
            """
            SELECT * FROM complaints
            WHERE title LIKE %s
            OR category LIKE %s
            OR status LIKE %s
            """,
            (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%"
            )
        )

    else:

        cursor.execute(
            "SELECT * FROM complaints"
        )

    complaints = cursor.fetchall()

    cursor.close()
    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="view_complaints.html",
        context={
            "request": request,
            "complaints": complaints,
            "search": search
        }
    )


@app.get("/admin")
def admin_panel(request: Request):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="civicconnect"
    )

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM complaints")

    complaints = cursor.fetchall()

    cursor.close()
    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "request": request,
            "complaints": complaints
        }
    )


@app.get("/resolve/{complaint_id}")
def resolve_complaint(complaint_id: int):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root@123",
        database="civicconnect"
    )

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE complaints
        SET status='Resolved'
        WHERE id=%s
        """,
        (complaint_id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return RedirectResponse(
        url="/admin",
        status_code=303
    )