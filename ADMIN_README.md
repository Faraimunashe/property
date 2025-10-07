# Property Platform - Admin Documentation

## Overview
The Property Platform includes a comprehensive admin panel that allows administrators to manage all aspects of the platform including users, properties, transactions, mortgages, and more.

## Admin Features

### 1. User Management (`/admin/users`)
- **View All Users**: Browse all platform users with pagination and search
- **User Details**: View detailed user profiles including role-specific information
- **User Verification**: Toggle user verification status
- **User Deletion**: Delete users (except admin users)
- **Role Filtering**: Filter users by role (Admin, Agent, Bank, Customer)
- **Search**: Search users by name or email

### 2. Category Management (`/admin/categories`)
- **Create Categories**: Add new property categories
- **Edit Categories**: Update existing category names
- **Delete Categories**: Remove categories (only if not used by properties)
- **View Usage**: See how many properties use each category

### 3. Type Management (`/admin/types`)
- **Create Types**: Add new property types
- **Edit Types**: Update existing type names
- **Delete Types**: Remove types (only if not used by properties)
- **View Usage**: See how many properties use each type

### 4. Property Management (`/admin/properties`)
- **View All Properties**: Browse all platform properties
- **Property Details**: View comprehensive property information
- **Status Management**: Toggle property availability status
- **Property Deletion**: Delete properties (only if no transactions exist)
- **Search & Filter**: Search by name, address, agent, or filter by status/category

### 5. Transaction Management (`/admin/transactions`)
- **View All Transactions**: Browse all platform transactions
- **Transaction Details**: View detailed transaction information
- **Status Updates**: Update transaction status (pending, completed, failed)
- **Search & Filter**: Search by user, property, amount, or filter by status/method

### 6. Mortgage Management (`/admin/mortgages`)
- **View All Mortgages**: Browse all mortgage applications
- **Mortgage Details**: View detailed mortgage information
- **Status Updates**: Update mortgage status (pending, approved, rejected)
- **Search & Filter**: Search by customer, bank, property, or filter by status

### 7. Reports & Analytics (`/admin/reports`)
- **Platform Statistics**: View comprehensive platform metrics
- **User Breakdown**: See user distribution by role
- **Property Analytics**: View property status and category distribution
- **Transaction Analytics**: View transaction volume and revenue
- **Recent Activity**: Monitor recent platform activity
- **Custom Reports**: Generate reports for specific date ranges

## Admin Dashboard Features

### Statistics Overview
- Total users, properties, transactions, and mortgages
- User breakdown by role (Agents, Banks, Customers)
- Property status distribution (Available vs Sold)
- Transaction status summary
- Mortgage approval rates

### Quick Actions
- Direct links to all management sections
- One-click access to common admin tasks

### Recent Activity Monitoring
- Latest user registrations
- Recent property listings
- Recent transactions
- Recent mortgage applications

## Security Features

### Access Control
- Admin-only routes with `@admin_required` decorator
- Role-based access control
- CSRF protection on all forms
- Input validation and sanitization

### Data Protection
- Audit trails for admin actions
- Confirmation dialogs for destructive actions
- Safe deletion (prevents deletion of data in use)

## Technical Implementation

### File Structure
```
app/
├── admin/
│   ├── __init__.py          # Admin blueprint
│   ├── routes.py            # All admin routes
│   └── utils.py             # Admin utility functions
├── templates/admin/
│   ├── layout.html          # Admin layout template
│   ├── dashboard.html       # Admin dashboard
│   ├── users/               # User management templates
│   ├── categories/          # Category management templates
│   ├── types/               # Type management templates
│   ├── properties/          # Property management templates
│   ├── transactions/        # Transaction management templates
│   ├── mortgages/           # Mortgage management templates
│   └── reports/             # Reports templates
└── forms.py                 # Admin-specific forms
```

### Key Components

#### Admin Blueprint
- Separate blueprint for admin functionality
- URL prefix `/admin` for all admin routes
- Centralized admin route management

#### Admin Forms
- `CategoryForm`: Create/edit property categories
- `TypeForm`: Create/edit property types
- `UserSearchForm`: Search and filter users
- `PropertySearchForm`: Search and filter properties
- `TransactionSearchForm`: Search and filter transactions
- `MortgageSearchForm`: Search and filter mortgages
- `ReportForm`: Generate custom reports

#### Admin Utilities
- `get_platform_statistics()`: Get comprehensive platform metrics
- `get_recent_activity()`: Get recent platform activity
- `search_users()`: Advanced user search with filters
- `search_properties()`: Advanced property search with filters
- `export_user_data()`: Export user data for reporting

## Usage Instructions

### Accessing Admin Panel
1. Log in with an admin account (role = 1)
2. Navigate to `/admin/dashboard` or use the main dashboard
3. Use the sidebar navigation to access different admin sections

### Managing Users
1. Go to `/admin/users`
2. Use search and filters to find specific users
3. Click "View Details" to see full user information
4. Use "Verify/Unverify" to manage user verification
5. Use "Delete" to remove users (with confirmation)

### Managing Categories/Types
1. Go to `/admin/categories` or `/admin/types`
2. Use the form at the top to add new items
3. Click "Edit" to modify existing items
4. Click "Delete" to remove items (only if not in use)

### Managing Properties
1. Go to `/admin/properties`
2. Use search and filters to find specific properties
3. Click "View Details" to see full property information
4. Use "Mark as Sold/Available" to change property status
5. Use "Delete" to remove properties (only if no transactions)

### Managing Transactions
1. Go to `/admin/transactions`
2. Use search and filters to find specific transactions
3. Click "View Details" to see full transaction information
4. Use the status update form to change transaction status

### Managing Mortgages
1. Go to `/admin/mortgages`
2. Use search and filters to find specific mortgages
3. Click "View Details" to see full mortgage information
4. Use the status update form to approve/reject mortgages

### Generating Reports
1. Go to `/admin/reports`
2. View platform statistics and recent activity
3. Use the custom report form to generate specific reports
4. Select report type and date range
5. Click "Generate Report" to create the report

## Best Practices

### Data Management
- Always verify data before making changes
- Use search and filters to find specific records
- Review details before making status changes
- Be cautious with deletion operations

### User Management
- Verify users before granting full access
- Monitor user activity for suspicious behavior
- Keep user information up to date
- Use role-based access appropriately

### System Monitoring
- Regularly check platform statistics
- Monitor transaction and mortgage volumes
- Review recent activity for anomalies
- Generate reports for business insights

## Troubleshooting

### Common Issues
1. **Access Denied**: Ensure you're logged in as an admin user
2. **Cannot Delete**: Check if the item is being used by other records
3. **Search Not Working**: Verify search terms and filters
4. **Form Errors**: Check for validation errors and required fields

### Support
For technical issues or questions about the admin panel, refer to the main application documentation or contact the development team.
