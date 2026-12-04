<<<<<<< HEAD
# SmartED - An E-Learning Platform

![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)
![Django](https://img.shields.io/badge/django-%23092E20.svg?style=for-the-badge&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)
![Visual Studio Code](https://img.shields.io/badge/Visual%20Studio%20Code-0078d7.svg?style=for-the-badge&logo=visual-studio-code&logoColor=white)

## Introduction
**SmartED** is an e-learning platform that allows instructors to create and upload online courses for students. It provides a user-friendly interface for creating and managing courses. Students can browse and enroll in courses of their choice. EduNexa also offers a dashboard for instructors to view their courses' analytics, such as enrollments. The platform includes Razorpay payment gateway integration, allowing instructors to monetize their courses and students to securely pay for premium content. Built with Python and Django, EduNexa follows best practices in web development and security.


## Table of Content
  * [Introduction](#introduction)
  * [Installation](#installation)
  * [Technologies Used](#technologies-used)
  * [Features](#features)
  * [Website Screenshots](#screenshots)
  * [Conclusion](#conclusion)

## Installation
1. Clone the repository:
```
Extract the given zip file. or clone the repository using the following command:

```
2. Navigate to the directory:
```
cd django-lms
```
3. Install the required dependencies:
```
pip install -r requirements.txt
```

4. Run the server:
```
python manage.py runserver
```
5. Open your web browser and go to http://localhost:8000.
  
  
## Technologies used
1. HTML
2. CSS
3. JavaScript
4. Python
5. Django

### Primary Modules used
1. Django==4.1.4
2. gunicorn==20.1.0
3. whitenoise==6.3.0
4. razorpay==1.4.2

## Payment Integration
EduNexa integrates with Razorpay payment gateway to process course payments:

1. **Secure Payments**: Students can securely pay for courses using credit/debit cards, UPI, and other payment methods supported by Razorpay.
2. **Payment Verification**: All payments are verified using Razorpay's signature verification to prevent fraud.
3. **Course Access Control**: Students gain access to course content only after successful payment verification.
4. **Payment Tracking**: The system maintains payment records including order IDs, payment status, and transaction details.

To configure Razorpay:
```
# Razorpay credentials are configured in settings.py
RAZORPAY_KEY_ID = 'your_key_id'
RAZORPAY_KEY_SECRET = 'your_key_secret'
```

## Features
1. User authentication and authorization.
2. Course management system for teachers to create, manage and publish courses.
3. View course and enrollment statistics, and more in Dashboard.
4. Course catalog with various categories
5. Responsive design for mobile and tablet devices


## Contributing
Contributions are welcome and encouraged! If you'd like to contribute to the project, please follow these steps:

1. Fork the repository
2. Create a new branch
3. Make your changes and commit them
4. Push your changes to your forked repository
5. Create a pull request

## Conclusion
SmartED is an online learning platform that allows instructors to create and sell courses to students created using Django.
=======
>>>>>>> f515b9d2d61b4eaab856e7c6e2cdd17ecf1d7d4f

