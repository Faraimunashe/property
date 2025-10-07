from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField, TextAreaField, IntegerField, FloatField, DateField, FileField
from wtforms.validators import DataRequired, Length, Optional, NumberRange, Email
from wtforms.widgets import TextArea

class PropertySearchForm(FlaskForm):
    """Form for searching properties"""
    search = StringField('Search', validators=[Optional()],
                        render_kw={"placeholder": "Search by location, property name...",
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    category = SelectField('Category', choices=[('', 'All Categories')],
                          render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    type = SelectField('Type', choices=[('', 'All Types')],
                      render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    min_price = StringField('Min Price', validators=[Optional()],
                           render_kw={"placeholder": "Min Price",
                                     "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    max_price = StringField('Max Price', validators=[Optional()],
                           render_kw={"placeholder": "Max Price",
                                     "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    min_bedrooms = SelectField('Min Bedrooms', choices=[('', 'Any'), ('1', '1+'), ('2', '2+'), ('3', '3+'), ('4', '4+'), ('5', '5+')],
                              render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    min_bathrooms = SelectField('Min Bathrooms', choices=[('', 'Any'), ('1', '1+'), ('2', '2+'), ('3', '3+'), ('4', '4+')],
                               render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class MortgageApplicationForm(FlaskForm):
    """Form for mortgage application"""
    bank = SelectField('Bank', validators=[DataRequired()],
                      render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    loan_term = SelectField('Loan Term (Years)', choices=[('15', '15 years'), ('20', '20 years'), ('25', '25 years'), ('30', '30 years')],
                           validators=[DataRequired()],
                           render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    credit_score = IntegerField('Credit Score', validators=[DataRequired(), NumberRange(min=300, max=850)],
                               render_kw={"placeholder": "Enter your credit score (300-850)",
                                         "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Submit Application', render_kw={"class": "w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})

class PersonalInfoForm(FlaskForm):
    """Form for personal information"""
    firstnames = StringField('First Names', validators=[DataRequired(), Length(min=2, max=100)],
                            render_kw={"placeholder": "Enter your first names",
                                      "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    surname = StringField('Surname', validators=[DataRequired(), Length(min=2, max=100)],
                         render_kw={"placeholder": "Enter your surname",
                                   "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    nationalid = StringField('National ID', validators=[DataRequired(), Length(min=5, max=20)],
                            render_kw={"placeholder": "Enter your national ID",
                                      "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female')],
                        validators=[DataRequired()],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    marital_status = SelectField('Marital Status', choices=[('single', 'Single'), ('married', 'Married'), ('divorced', 'Divorced'), ('widowed', 'Widowed')],
                                validators=[DataRequired()],
                                render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    address = TextAreaField('Address', validators=[DataRequired(), Length(min=10, max=500)],
                           render_kw={"placeholder": "Enter your full address",
                                     "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                     "rows": 3})
    phone = StringField('Phone Number', validators=[DataRequired(), Length(min=10, max=15)],
                       render_kw={"placeholder": "Enter your phone number",
                                 "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Save Personal Information', render_kw={"class": "w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class EmploymentInfoForm(FlaskForm):
    """Form for employment information"""
    position = StringField('Position/Job Title', validators=[DataRequired(), Length(min=2, max=100)],
                          render_kw={"placeholder": "Enter your job title",
                                    "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    company = StringField('Company Name', validators=[DataRequired(), Length(min=2, max=100)],
                         render_kw={"placeholder": "Enter your company name",
                                   "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    income = FloatField('Monthly Income (USD)', validators=[DataRequired(), NumberRange(min=100, max=100000)],
                       render_kw={"placeholder": "Enter your monthly income",
                                 "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    started_on = DateField('Employment Start Date', validators=[DataRequired()],
                          render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    ending_on = DateField('Employment End Date (Optional)', validators=[Optional()],
                         render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Save Employment Information', render_kw={"class": "w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class PurchaseForm(FlaskForm):
    """Form for direct property purchase"""
    payment_method = SelectField('Payment Method', 
                                choices=[('paynow', 'PayNow'), ('ecocash', 'EcoCash'), ('onemoney', 'OneMoney')],
                                validators=[DataRequired()],
                                render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    phone_number = StringField('Mobile Money Phone Number', validators=[DataRequired(), Length(min=10, max=15)],
                              render_kw={"placeholder": "Enter your mobile money phone number",
                                        "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    confirm_purchase = SelectField('Confirm Purchase', 
                                  choices=[('yes', 'Yes, I confirm this purchase')],
                                  validators=[DataRequired()],
                                  render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Complete Purchase', render_kw={"class": "w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition duration-200 font-medium"})
