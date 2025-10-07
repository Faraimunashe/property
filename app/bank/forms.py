from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional

class MortgageSearchForm(FlaskForm):
    """Form for searching mortgages"""
    search = StringField('Search', validators=[Optional()],
                        render_kw={"placeholder": "Search by customer name or email",
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    status = SelectField('Status', choices=[('', 'All Statuses'), ('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class CustomerSearchForm(FlaskForm):
    """Form for searching customers"""
    search = StringField('Search', validators=[Optional()],
                        render_kw={"placeholder": "Search by customer name or email",
                                  "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    submit = SubmitField('Search', render_kw={"class": "w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})

class MortgageStatusForm(FlaskForm):
    """Form for updating mortgage status"""
    status = SelectField('Status', choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')],
                        validators=[DataRequired()],
                        render_kw={"class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"})
    notes = TextAreaField('Notes', validators=[Optional()],
                         render_kw={"placeholder": "Add any notes about this decision...",
                                   "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent",
                                   "rows": 3})
    submit = SubmitField('Update Status', render_kw={"class": "w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition duration-200 font-medium"})
