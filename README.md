# Cloud-Based File Storage & Sharing System

A cloud-based file storage and sharing web application built using Python, Flask, MySQL, Docker, and Amazon Web Services (AWS S3).

Users can register, securely log in, upload files to cloud storage, download their files, generate temporary sharing links, and monitor their file activities.

## Features

- **User Authentication:** User registration, login, and logout.
- **Cloud File Storage:** Upload files directly to Amazon S3.
- **File Download:** Download previously uploaded files.
- **File Sharing:** Generate temporary sharing links that expire after 60 minutes.
- **File Management:** Delete uploaded files from S3.
- **Activity History:** Track registration, login, upload, download, sharing, and deletion activities.
- **Upload Validation:** Restrict unsupported file extensions and empty files.
- **File Size Limit:** Maximum upload size of 10 MB.
- **Password Security:** Store passwords using secure password hashing.
- **CSRF Protection:** Protect form submissions against Cross-Site Request Forgery.
- **Database Integration:** Store user and file information in MySQL.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Database |
| SQLAlchemy | Database ORM |
| Amazon S3 | Cloud file storage |
| Boto3 | AWS integration |
| Docker | MySQL containerization |
| Flask-Login | User authentication |
| Flask-WTF | CSRF protection |
| Git and GitHub | Version control |

## Project Structure

```text
cloud-file-storage-system/
│
├── app/
│   ├── templates/
│   ├── static/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   └── s3_service.py
│
├── docs/
├── tests/
│
├── .env.example
├── .gitignore
├── compose.yaml
├── requirements.txt
├── run.py
├── test_db.py
├── test_s3.py
└── README.md
```

## Prerequisites

Install the following before running the application:

- Python 3
- Docker Desktop
- AWS account
- Git

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd cloud-file-storage-system
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows Git Bash:

```bash
source venv/Scripts/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your local `.env` file using the example:

```bash
cp .env.example .env
```

Update `.env` with your own secret key, AWS credentials, S3 bucket name, and MySQL configuration.

**Never upload your actual `.env` file or AWS credentials to GitHub.**

### 5. Start MySQL using Docker

```bash
docker compose up -d
```

Check the container:

```bash
docker compose ps
```

### 6. Create database tables

```bash
python -c 'from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all(); print("Database tables ready")'
```

### 7. Run the application

```bash
python run.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## AWS Configuration

1. Create an Amazon S3 bucket.
2. Configure the bucket in your `.env` file.
3. Create an IAM user with the required S3 permissions.
4. Configure AWS access credentials locally.
5. Keep the bucket private and enable S3 Block Public Access.

The application uses Boto3 to communicate with Amazon S3.

## File Upload Restrictions

The application currently supports common:

- Documents: PDF, TXT, DOC, DOCX, XLS, XLSX, PPT, PPTX, CSV
- Images: PNG, JPG, JPEG, GIF, WEBP
- Audio: MP3, WAV
- Videos: MP4, MOV
- Archives: ZIP

Maximum file size: **10 MB**.

## Security

- Password hashing
- CSRF protection
- Authenticated application routes
- User-based file ownership checks
- File extension validation
- Private S3 bucket configuration
- Temporary pre-signed sharing links
- Environment variables for sensitive configuration

Note: File extension validation is a basic security measure and does not replace malware scanning or file-content inspection.

## Project Status

Core application features implemented and undergoing final testing.

## Author

Developed as part of a Cloud Computing internship project.

## License

This project is available for educational and learning purposes.

## Application Screenshots

### 1. Home Page
![CloudVault Home Page](screenshots/home.png)

### 2. Application Features
![CloudVault Features](screenshots/features.png)

### 3. User Registration
![CloudVault Registration](screenshots/register.png)

### 4. Login
![CloudVault Login](screenshots/login.png)

![CloudVault Login - Additional View](screenshots/login-extra.png)

### 5. Dashboard
![Empty Dashboard](screenshots/dashboard-empty.png)

![Dashboard with Uploaded File](screenshots/dashboard-uploaded.png)

![Dashboard Files View](screenshots/dashboard-files.png)

### 7. File Sharing
![CloudVault File Sharing](screenshots/file-sharing.png)

### 6. Activity History
![CloudVault Activity History](screenshots/activity-history.png)