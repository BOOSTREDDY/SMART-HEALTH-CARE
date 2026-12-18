# Smart Healthcare - Hospital Recommendation System

## Setup (Windows / HP EliteBook)
1. Install Python 3.10+ and MySQL Server.
2. Open a terminal in this folder and run:
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
3. Create database:   mysql -u root -p < database.sql
4. Open db.py and put YOUR MySQL password.
5. Train the model:   python train_model.py
6. Create admin user: python create_admin.py   (admin@smarthealth.com / admin123)
7. Run the website:   python app.py
8. Open http://127.0.0.1:5000
