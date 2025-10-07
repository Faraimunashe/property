from flask import Blueprint, render_template, redirect, url_for, flash, session, request, current_app
from flask_login import login_user, logout_user, login_required, current_user
from flask_mail import Message
from passlib.hash import sha256_crypt
from . import db, mail
from app.forms import *
from app.models import User, Agent, Bank, CustomerPersonal, CustomerEmployment, AgentBalance
import os
from werkzeug.utils import secure_filename

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/', methods=['GET', 'POST'])
def index():
    """Home page - redirect to login or dashboard based on auth status"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        password = form.password.data
        
        user = User.query.filter_by(email=email).first()
        
        if user and sha256_crypt.verify(password, user.password):
            if not user.verified:
                flash('Please verify your email address before signing in. Check your inbox for a verification link.', 'error')
                return render_template('auth/login.html', form=form, title='Sign In')
            
            login_user(user, remember=True)
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['user_role'] = user.role
            
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Redirect to next page if specified, otherwise dashboard
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('dashboard.dashboard'))
        else:
            flash('Invalid email or password. Please try again.', 'error')

    return render_template('auth/login.html', form=form, title='Sign In')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Role selection page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    
    form = RoleSelectionForm()
    
    if form.validate_on_submit():
        role = int(form.role.data)
        return redirect(url_for('auth.register_role', role=role))
    
    return render_template('auth/register.html', form=form, title='Select Your Role')

@auth_bp.route('/register/<int:role>', methods=['GET', 'POST'])
def register_role(role):
    """Role-specific registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.dashboard'))
    
    if role not in [2, 3, 4]:  # Only allow Agent, Bank, Customer
        flash('Invalid role selection.', 'error')
        return redirect(url_for('auth.register'))
    
    # Select appropriate form based on role
    if role == 2:  # Agent
        form = AgentRegistrationForm()
        template = 'auth/register_agent.html'
        title = 'Register as Agent'
    elif role == 3:  # Bank
        form = BankRegistrationForm()
        template = 'auth/register_bank.html'
        title = 'Register as Bank'
    else:  # Customer
        form = CustomerRegistrationForm()
        template = 'auth/register_customer.html'
        title = 'Register as Customer'
    
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.lower().strip()
        password = form.password.data
        phone = form.phone.data.strip()
        address = form.address.data.strip()
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('An account with this email already exists. Please sign in instead.', 'error')
            return redirect(url_for('auth.login'))
        
        try:
            # Create new user
            password_hash = sha256_crypt.hash(password)
            new_user = User(email=email, password=password_hash, name=name, role=role)
            db.session.add(new_user)
            db.session.flush()  # Get the user ID
            
            # Create role-specific profile
            if role == 2:  # Agent
                agent = Agent(
                    user_id=new_user.id,
                    fullname=form.fullname.data.strip(),
                    phone=phone,
                    address=address
                )
                db.session.add(agent)
                db.session.flush()
                
                # Create agent balance
                balance = AgentBalance(agent_id=agent.id, balance=0.00)
                db.session.add(balance)
                
            elif role == 3:  # Bank
                bank = Bank(
                    user_id=new_user.id,
                    name=form.bank_name.data.strip(),
                    phone=phone,
                    address=address
                )
                db.session.add(bank)
                
            else:  # Customer
                customer = CustomerPersonal(
                    user_id=new_user.id,
                    firstnames=form.firstnames.data.strip(),
                    surname=form.surname.data.strip(),
                    nationalid=form.nationalid.data.strip(),
                    gender=form.gender.data,
                    marital_status=form.marital_status.data,
                    address=address,
                    phone=phone
                )
                db.session.add(customer)
            
            db.session.commit()
            
            # Send verification email
            send_verification_email(new_user)
            
            flash('Account created successfully! Please check your email to verify your account.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while creating your account. Please try again.', 'error')
    
    return render_template(template, form=form, title=title, role=role)

@auth_bp.route('/verify-email/<token>')
def verify_email(token):
    """Email verification endpoint"""
    user = User.query.filter_by(email_verification_token=token).first()
    
    if user and not user.verified:
        if user.verify_email(token):
            db.session.commit()
            flash('Your email has been verified successfully! You can now sign in.', 'success')
        else:
            flash('Invalid verification token.', 'error')
    else:
        flash('Invalid or expired verification token.', 'error')
    
    return redirect(url_for('auth.login'))

@auth_bp.route('/resend-verification', methods=['GET', 'POST'])
def resend_verification():
    """Resend verification email"""
    if request.method == 'POST':
        email = request.form.get('email', '').lower().strip()
        user = User.query.filter_by(email=email).first()
        
        if user and not user.verified:
            send_verification_email(user)
            flash('Verification email sent! Please check your inbox.', 'success')
        else:
            flash('Email not found or already verified.', 'error')
    
    return render_template('auth/resend_verification.html', title='Resend Verification')

def send_verification_email(user):
    """Send email verification to user"""
    try:
        msg = Message(
            'Verify Your Email - Property Platform',
            sender=current_app.config['MAIL_DEFAULT_SENDER'],
            recipients=[user.email]
        )
        
        verification_url = url_for('auth.verify_email', token=user.email_verification_token, _external=True)
        
        msg.html = f"""
        <h2>Welcome to Property Platform!</h2>
        <p>Hello {user.name},</p>
        <p>Thank you for registering with us. Please click the link below to verify your email address:</p>
        <p><a href="{verification_url}" style="background-color: #4F46E5; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Verify Email</a></p>
        <p>If the button doesn't work, copy and paste this link into your browser:</p>
        <p>{verification_url}</p>
        <p>This link will expire in 24 hours.</p>
        <p>Best regards,<br>Property Platform Team</p>
        """
        
        mail.send(msg)
    except Exception as e:
        print(f"Error sending email: {e}")
        flash('Error sending verification email. Please try again later.', 'error')

@auth_bp.route('/logout', methods=['GET', 'POST'])
@login_required
def logout():
    """User logout"""
    user_name = current_user.name
    logout_user()
    session.clear()
    flash(f'You have been logged out successfully. Goodbye, {user_name}!', 'success')
    return redirect(url_for('auth.login'))