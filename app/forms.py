from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, DecimalField, IntegerField, SelectField, DateField, DateTimeField, TimeField, TextAreaField, RadioField, HiddenField, BooleanField, SelectMultipleField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, Regexp, Optional, ValidationError
from wtforms_sqlalchemy.fields import QuerySelectField
from datetime import datetime, date, time, timedelta
from flask_wtf.file import FileField, FileAllowed, FileRequired, MultipleFileField
from app.models import User


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()], 
                       render_kw={"placeholder": "Enter your email", "autofocus": True, 
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)], 
                           render_kw={"placeholder": "Enter your password", 
                                     "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Sign In', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class RoleSelectionForm(FlaskForm):
    role = RadioField('Select Your Role', 
                     choices=[('2', 'Agent - List and sell properties'), 
                             ('3', 'Bank - Provide mortgage loans'), 
                             ('4', 'Customer - Buy properties')],
                     validators=[DataRequired()],
                     render_kw={"class": "space-y-3"})
    submit = SubmitField('Continue', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class BaseRegistrationForm(FlaskForm):
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=50)], 
                      render_kw={"placeholder": "Enter your full name", "autofocus": True,
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    email = StringField('Email', validators=[DataRequired(), Email()], 
                       render_kw={"placeholder": "Enter your email",
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)], 
                           render_kw={"placeholder": "Create a password",
                                     "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')], 
                                   render_kw={"placeholder": "Confirm your password",
                                             "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)], 
                       render_kw={"placeholder": "Enter your phone number",
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    address = TextAreaField('Address', validators=[DataRequired(), Length(min=10, max=200)], 
                           render_kw={"placeholder": "Enter your full address",
                                     "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                     "rows": 3})

class AgentRegistrationForm(BaseRegistrationForm):
    fullname = StringField('Business/Full Name', validators=[DataRequired(), Length(min=2, max=100)], 
                          render_kw={"placeholder": "Enter your business or full name",
                                    "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Register as Agent', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

class BankRegistrationForm(BaseRegistrationForm):
    bank_name = StringField('Bank Name', validators=[DataRequired(), Length(min=2, max=100)], 
                           render_kw={"placeholder": "Enter your bank name",
                                     "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Register as Bank', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

class CustomerRegistrationForm(BaseRegistrationForm):
    firstnames = StringField('First Names', validators=[DataRequired(), Length(min=2, max=100)], 
                            render_kw={"placeholder": "Enter your first names",
                                      "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    surname = StringField('Surname', validators=[DataRequired(), Length(min=2, max=100)], 
                         render_kw={"placeholder": "Enter your surname",
                                   "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    nationalid = StringField('National ID', validators=[DataRequired(), Length(min=8, max=20)], 
                            render_kw={"placeholder": "Enter your national ID",
                                      "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    gender = SelectField('Gender', choices=[('', 'Select Gender'), ('Male', 'Male'), ('Female', 'Female')], 
                        validators=[DataRequired()],
                        render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    marital_status = SelectField('Marital Status', 
                                choices=[('', 'Select Status'), ('Single', 'Single'), ('Married', 'Married'), ('Divorced', 'Divorced'), ('Widowed', 'Widowed')], 
                                validators=[DataRequired()],
                                render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Register as Customer', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

class CustomerEmploymentForm(FlaskForm):
    position = StringField('Position/Job Title', validators=[DataRequired(), Length(min=2, max=100)], 
                          render_kw={"placeholder": "Enter your job position",
                                    "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    company = StringField('Company Name', validators=[DataRequired(), Length(min=2, max=100)], 
                         render_kw={"placeholder": "Enter your company name",
                                   "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    started_on = DateField('Employment Start Date', validators=[DataRequired()], 
                          render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    ending_on = DateField('Employment End Date (Leave blank if current)', 
                         render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    income = DecimalField('Monthly Income', validators=[DataRequired(), NumberRange(min=0)], 
                         render_kw={"placeholder": "Enter your monthly income",
                                   "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proof_of_income = FileField('Proof of Income (PDF/Image)', 
                               validators=[FileAllowed(['pdf', 'jpg', 'jpeg', 'png'], 'Only PDF and image files are allowed!')],
                               render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Complete Registration', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

# Admin Forms
class CategoryForm(FlaskForm):
    name = StringField('Category Name', validators=[DataRequired(), Length(min=2, max=50)], 
                      render_kw={"placeholder": "Enter category name", "autofocus": True,
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Save Category', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class TypeForm(FlaskForm):
    name = StringField('Type Name', validators=[DataRequired(), Length(min=2, max=50)], 
                      render_kw={"placeholder": "Enter type name", "autofocus": True,
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Save Type', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class UserSearchForm(FlaskForm):
    search = StringField('Search Users', 
                        render_kw={"placeholder": "Search by name, email, or role", 
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    role = SelectField('Filter by Role', 
                      choices=[('', 'All Roles'), ('1', 'Admin'), ('2', 'Agent'), ('3', 'Bank'), ('4', 'Customer')],
                      render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    verified = SelectField('Verification Status', 
                          choices=[('', 'All'), ('true', 'Verified'), ('false', 'Unverified')],
                          render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200"})

class PropertySearchForm(FlaskForm):
    search = StringField('Search Properties', 
                        render_kw={"placeholder": "Search by name, address, or agent", 
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    status = SelectField('Status', 
                        choices=[('', 'All Status'), ('available', 'Available'), ('sold', 'Sold')],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    category = SelectField('Category', 
                          choices=[('', 'All Categories')],
                          render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200"})

class TransactionSearchForm(FlaskForm):
    search = StringField('Search Transactions', 
                        render_kw={"placeholder": "Search by user, property, or amount", 
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    status = SelectField('Status', 
                        choices=[('', 'All Status'), ('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed')],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    method = SelectField('Payment Method', 
                        choices=[('', 'All Methods'), ('paynow', 'PayNow'), ('ecocash', 'EcoCash'), ('onemoney', 'OneMoney')],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200"})

class MortgageSearchForm(FlaskForm):
    search = StringField('Search Mortgages', 
                        render_kw={"placeholder": "Search by customer, bank, or property", 
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    status = SelectField('Status', 
                        choices=[('', 'All Status'), ('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200"})

class ReportForm(FlaskForm):
    report_type = SelectField('Report Type', 
                             choices=[('users', 'User Statistics'), ('properties', 'Property Statistics'), 
                                     ('transactions', 'Transaction Report'), ('mortgages', 'Mortgage Report')],
                             validators=[DataRequired()],
                             render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    start_date = DateField('Start Date', 
                          render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    end_date = DateField('End Date', 
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Generate Report', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

# Agent Forms
class PropertyForm(FlaskForm):
    title = StringField('Property Title', validators=[DataRequired(), Length(min=2, max=100)], 
                       render_kw={"placeholder": "Enter property title", "autofocus": True,
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    location = StringField('Location', validators=[DataRequired(), Length(min=5, max=200)], 
                          render_kw={"placeholder": "Enter property location",
                                    "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    description = TextAreaField('Description', validators=[DataRequired(), Length(min=20, max=2000)], 
                               render_kw={"placeholder": "Describe the property in detail",
                                         "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                         "rows": 5})
    bedrooms = IntegerField('Number of Bedrooms', validators=[DataRequired(), NumberRange(min=1, max=20)], 
                           render_kw={"placeholder": "Enter number of bedrooms",
                                     "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    bathrooms = IntegerField('Number of Bathrooms', validators=[DataRequired(), NumberRange(min=1, max=20)], 
                            render_kw={"placeholder": "Enter number of bathrooms",
                                      "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    area = DecimalField('Area (sqm)', validators=[DataRequired(), NumberRange(min=1, max=10000)], 
                       render_kw={"placeholder": "Enter area in square meters",
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    category = SelectField('Category', coerce=int, validators=[DataRequired()],
                          render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    type = SelectField('Property Type', coerce=int, validators=[DataRequired()],
                      render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    images = MultipleFileField('Property Images', validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Only image files are allowed!')],
                              render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                        "multiple": True, "accept": "image/*"})
    submit = SubmitField('Save Property', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PropertyFeaturesForm(FlaskForm):
    age = IntegerField('Property Age (years)', validators=[NumberRange(min=0, max=200)], 
                      render_kw={"placeholder": "Enter property age in years",
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    condition_score = SelectField('Condition Score', choices=[(i, f'{i}/10') for i in range(1, 11)], 
                                 coerce=int, validators=[DataRequired()],
                                 render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    renovation_year = IntegerField('Last Renovation Year', validators=[NumberRange(min=1900, max=2024)], 
                                  render_kw={"placeholder": "Enter year of last renovation",
                                            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proximity_schools = DecimalField('Distance to Schools (km)', validators=[NumberRange(min=0, max=100)], 
                                    render_kw={"placeholder": "Distance to nearest schools",
                                              "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proximity_hospitals = DecimalField('Distance to Hospitals (km)', validators=[NumberRange(min=0, max=100)], 
                                      render_kw={"placeholder": "Distance to nearest hospitals",
                                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proximity_transport = DecimalField('Distance to Transport (km)', validators=[NumberRange(min=0, max=100)], 
                                      render_kw={"placeholder": "Distance to nearest transport",
                                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    neighborhood_rating = SelectField('Neighborhood Rating', choices=[(i, f'{i}/10') for i in range(1, 11)], 
                                     coerce=int, validators=[DataRequired()],
                                     render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Save Features', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

class PropertyPriceForm(FlaskForm):
    amount = DecimalField('Property Price', validators=[DataRequired(), NumberRange(min=1, max=10000000)], 
                         render_kw={"placeholder": "Enter property price",
                                   "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    use_ml_prediction = HiddenField('Use ML Prediction', default='false')
    submit = SubmitField('Set Price', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PropertyImageForm(FlaskForm):
    images = MultipleFileField('Property Images', 
                              validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Only image files are allowed!')],
                              render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                        "multiple": True})
    submit = SubmitField('Upload Images', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

class AmenityForm(FlaskForm):
    name = StringField('Amenity Name', validators=[DataRequired(), Length(min=2, max=100)], 
                      render_kw={"placeholder": "Enter amenity name",
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    description = TextAreaField('Description', validators=[Optional(), Length(max=500)],
                               render_kw={"placeholder": "Enter amenity description (optional)",
                                         "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                         "rows": 3})
    category = SelectField('Category', choices=[
        ('', 'Select Category'),
        ('indoor', 'Indoor'),
        ('outdoor', 'Outdoor'),
        ('security', 'Security'),
        ('kitchen', 'Kitchen'),
        ('bathroom', 'Bathroom'),
        ('living', 'Living Space'),
        ('utility', 'Utility'),
        ('other', 'Other')
    ], validators=[Optional()],
    render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    icon = StringField('Icon Class', validators=[Optional(), Length(max=50)],
                      render_kw={"placeholder": "e.g., fas fa-swimming-pool",
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Save Amenity', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PropertySearchForm(FlaskForm):
    search = StringField('Search Properties', 
                        render_kw={"placeholder": "Search by name, address, or description", 
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    status = SelectField('Status', 
                        choices=[('', 'All Status'), ('available', 'Available'), ('sold', 'Sold')],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    category = SelectField('Category', 
                          choices=[('', 'All Categories')],
                          render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition duration-200"})

class WithdrawalRequestForm(FlaskForm):
    amount = DecimalField('Withdrawal Amount', validators=[DataRequired(), NumberRange(min=1, max=100000)], 
                         render_kw={"placeholder": "Enter amount to withdraw",
                                   "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    request_reason = TextAreaField('Reason for Withdrawal', validators=[Length(max=500)], 
                                  render_kw={"placeholder": "Optional: Explain why you need this withdrawal",
                                            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                            "rows": 3})
    submit = SubmitField('Request Withdrawal', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

# Multi-step Property Forms
class PropertyStep1Form(FlaskForm):
    """Step 1: Basic Property Information"""
    title = StringField('Property Title', validators=[DataRequired(), Length(min=5, max=100)], 
                       render_kw={"placeholder": "e.g., Beautiful 3BR House in Downtown", "autofocus": True,
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    location = StringField('Location', validators=[DataRequired(), Length(min=5, max=200)], 
                          render_kw={"placeholder": "e.g., 123 Main St, City, State",
                                    "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    description = TextAreaField('Description', validators=[DataRequired(), Length(min=20, max=2000)], 
                               render_kw={"placeholder": "Describe the property in detail...",
                                         "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                         "rows": 5})
    bedrooms = IntegerField('Bedrooms', validators=[DataRequired(), NumberRange(min=1, max=20)], 
                           render_kw={"placeholder": "Number of bedrooms",
                                     "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    bathrooms = IntegerField('Bathrooms', validators=[DataRequired(), NumberRange(min=1, max=20)], 
                            render_kw={"placeholder": "Number of bathrooms",
                                      "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    area = DecimalField('Area (sqm)', validators=[DataRequired(), NumberRange(min=1, max=10000)], 
                       render_kw={"placeholder": "Area in square meters",
                                 "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    category = SelectField('Category', coerce=int, validators=[DataRequired()],
                          render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    type = SelectField('Property Type', coerce=int, validators=[DataRequired()],
                      render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    next_step = SubmitField('Next: Add Features', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PropertyStep2Form(FlaskForm):
    """Step 2: Property Features for ML"""
    age = IntegerField('Property Age (years)', validators=[Optional(), NumberRange(min=0, max=200)], 
                      render_kw={"placeholder": "Age of the property",
                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    condition_score = SelectField('Condition Score', choices=[(i, f'{i}/10 - {"Excellent" if i >= 9 else "Very Good" if i >= 7 else "Good" if i >= 5 else "Fair" if i >= 3 else "Poor"}') for i in range(1, 11)], 
                                 coerce=int, validators=[DataRequired()],
                                 render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    renovation_year = IntegerField('Last Renovation Year', validators=[Optional(), NumberRange(min=1900, max=2024)], 
                                  render_kw={"placeholder": "Year of last major renovation",
                                            "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proximity_schools = DecimalField('Distance to Schools (km)', validators=[Optional(), NumberRange(min=0, max=100)], 
                                    render_kw={"placeholder": "Distance to nearest schools",
                                              "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proximity_hospitals = DecimalField('Distance to Hospitals (km)', validators=[Optional(), NumberRange(min=0, max=100)], 
                                      render_kw={"placeholder": "Distance to nearest hospitals",
                                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    proximity_transport = DecimalField('Distance to Transport (km)', validators=[Optional(), NumberRange(min=0, max=100)], 
                                      render_kw={"placeholder": "Distance to nearest transport",
                                                "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    neighborhood_rating = SelectField('Neighborhood Rating', choices=[(i, f'{i}/10 - {"Excellent" if i >= 9 else "Very Good" if i >= 7 else "Good" if i >= 5 else "Fair" if i >= 3 else "Poor"}') for i in range(1, 11)], 
                                     coerce=int, validators=[DataRequired()],
                                     render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    previous_step = SubmitField('Previous', render_kw={"class": "w-full bg-gray-500 text-white py-3 px-4 rounded-lg hover:bg-gray-600 transition duration-200 font-medium"})
    next_step = SubmitField('Next: Add Images', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PropertyStep3Form(FlaskForm):
    """Step 3: Images and Amenities"""
    images = MultipleFileField('Property Images', 
                              validators=[FileAllowed(['jpg', 'jpeg', 'png', 'gif', 'webp'], 'Only image files are allowed!')],
                              render_kw={"class": "hidden", "multiple": True, "accept": "image/*"})
    amenities = SelectMultipleField('Select Amenities', 
                                   choices=[],  # Will be populated dynamically
                                   coerce=int,
                                   render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    custom_amenity = StringField('Add Custom Amenity', validators=[Optional(), Length(max=100)],
                                render_kw={"placeholder": "Enter custom amenity name",
                                          "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    previous_step = SubmitField('Previous', render_kw={"class": "w-full bg-gray-500 text-white py-3 px-4 rounded-lg hover:bg-gray-600 transition duration-200 font-medium"})
    next_step = SubmitField('Next: Set Price', render_kw={"class": "w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PropertyStep4Form(FlaskForm):
    """Step 4: ML Price Prediction and Final Price"""
    ml_suggested_price = DecimalField('ML Suggested Price', validators=[Optional()],
                                     render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg bg-gray-100", "readonly": True})
    ml_confidence = DecimalField('Confidence Score', validators=[Optional()],
                                render_kw={"class": "w-full px-4 py-3 border border-gray-300 rounded-lg bg-gray-100", "readonly": True})
    accept_ml_price = BooleanField('Accept ML Suggested Price')
    custom_price = DecimalField('Custom Price', validators=[Optional(), NumberRange(min=1, max=10000000)],
                               render_kw={"placeholder": "Enter your preferred price",
                                         "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    final_price = DecimalField('Final Price', validators=[DataRequired(), NumberRange(min=1, max=10000000)],
                              render_kw={"placeholder": "Final property price",
                                        "class": "w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    previous_step = SubmitField('Previous', render_kw={"class": "w-full bg-gray-500 text-white py-3 px-4 rounded-lg hover:bg-gray-600 transition duration-200 font-medium"})
    submit = SubmitField('Complete Property Listing', render_kw={"class": "w-full bg-green-600 text-white py-3 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

