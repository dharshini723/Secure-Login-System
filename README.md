# Secure-Login-System
Secure Login System
Secure Login System

A secure authentication web application built with Python, Flask, and SQLite that implements modern security practices, including password hashing with Argon2, secure session management, protection against SQL injection, and optional Two-Factor Authentication (2FA).

Overview

Authentication is a critical component of web application security. Weak login systems can expose users to credential theft, account compromise, and unauthorized access.

This project demonstrates how to build a secure login system by implementing industry-standard security controls such as password hashing, input validation, rate limiting, session management, and optional multi-factor authentication.

Features
User registration and login
Password hashing using Argon2
Secure password verification
Input validation and password strength enforcement
Protection against SQL injection through SQLAlchemy ORM
Session management using Flask-Login
Secure logout functionality
CSRF protection with Flask-WTF
Rate limiting to mitigate brute-force attacks
Optional Time-Based One-Time Password (TOTP) Two-Factor Authentication (2FA)
QR code generation for authenticator applications
Security Features
Password Security
Passwords are never stored in plain text.
Passwords are hashed using Argon2, a memory-hard password hashing algorithm.
Unique salts are automatically generated for each password.
Password verification uses secure comparison methods.
SQL Injection Protection
All database interactions are handled using SQLAlchemy ORM.
User input is never directly concatenated into SQL queries.
Session Security
Secure session handling using Flask-Login.
Logout functionality invalidates active sessions.
Session cookies are configured with:
HttpOnly
SameSite=Lax
Secure (recommended in production)
Two-Factor Authentication (2FA)
TOTP-based authentication using PyOTP.
QR code generation for easy setup.
Compatible with:
Google Authenticator
Microsoft Authenticator
Authy
Brute-Force Protection
Rate limiting on login attempts using Flask-Limiter.
Technology Stack
Backend
Python 3.10+
Flask
Database
SQLite (development)
PostgreSQL or MySQL (recommended for production)
Frontend
HTML
Jinja2 Templates
Security Libraries
Argon2
Flask-Login
Flask-WTF
Flask-Limiter
PyOTP

Usage
User Registration
Open the registration page.
Enter a username, email address, and password.
Submit the registration form.
User Login
Enter your email address and password.
If 2FA is enabled, provide the one-time code from your authenticator application.
Access the dashboard after successful authentication.
Enable Two-Factor Authentication
Log in to your account.
Click Enable 2FA.
Scan the generated QR code using an authenticator application.
Confirm setup and use generated codes during future logins.
Logout

Click the Logout button to terminate the current session securely.

Password Requirements

Passwords must contain:

At least 8 characters
One uppercase letter
One lowercase letter
One numeric digit
One special character

Example:

Secure@123
Security Best Practices Implemented
Password hashing with Argon2
CSRF protection
SQL injection prevention
Session management
Secure cookie settings
Rate limiting
Password complexity enforcement
Generic authentication error messages
Optional multi-factor authentication
Future Enhancements
Email verification
Password reset functionality
Account lockout after repeated failed login attempts
Audit logging
Device recognition
Role-Based Access Control (RBAC)
OAuth and social login support
Encrypted storage of TOTP secrets
Login notifications and alerts
Limitations
SQLite is intended for development environments only.
TOTP secrets are currently stored in plain text and should be encrypted in production.
Email verification is not implemented.
Password reset functionality is not included.
