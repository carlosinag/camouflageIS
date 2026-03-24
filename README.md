# PNP Asset Reporting System

A Django-based web application for managing computer asset reports across PNP divisions and offices.

## Features

### User Management
- **Admin**: Can create division accounts, review reports, and access all system features
- **Division Users**: Can submit and manage reports for their assigned division only
- Role-based access control with proper authentication

### Asset Reporting
- **Bulk Reporting**: Submit multiple computer units in a single report
- **Comprehensive Data Fields**: All required PNP asset information including:
  - Computer Unit Details (Type, Name, Section)
  - PNP Standard Applications (OS, PNP-CIS, Antivirus, Office, Other IS)
  - Hardware Specifications (Processor, Memory, Storage, Graphics, Monitor)
  - Acquisition Information (Type, Year, Issued To, Contact)
  - Status Tracking (Remarks, Serial Number, CyberReason Installation)

### Workflow Management
- **Auto-Acceptance**: Reports are automatically accepted upon submission
- **Admin Review**: Admin can mark reports as reviewed
- **Edit Control**: Reports can be edited before admin review, become read-only after
- **Status Tracking**: Clear visual indicators for pending/reviewed status

### User Interface
- **Responsive Design**: Works on desktop and mobile devices
- **Modern UI**: Bootstrap 5 with Font Awesome icons
- **Dashboard**: Overview of reports and statistics
- **Detailed Views**: Comprehensive report and computer unit details

## Quick Start

### Prerequisites
- Python 3.8+
- Django 5.1

### Installation

1. **Clone and Setup**
   ```bash
   cd "c:\Users\sinag\Desktop\OJT\IS SINAG\prototype3"
   ```

2. **Install Dependencies**
   ```bash
   pip install django
   ```

3. **Run Migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

6. **Access Application**
   - Web Interface: http://127.0.0.1:8000
   - Admin Panel: http://127.0.0.1:8000/admin

### Default Test Accounts

**Admin Account:**
- Username: `admin`
- Password: (set during superuser creation)

**Division User Accounts:**
- **Note**: Division users must be created by the admin via the Django Admin panel
- Admin can create accounts for any of the available divisions:
  - IT Department (IT)
  - Human Resources (HR)
  - Finance Division (FIN)
  - Operations (OPS)
  - Administrative (ADMIN)

## Usage Guide

### For Admin Users
1. **Login** with admin credentials
2. **Manage Users** via Admin Panel (/admin)
3. **Create Divisions** and assign users
4. **Review Reports** from dashboard
5. **Mark Reports** as reviewed when complete

### For Division Users
1. **Login** with assigned credentials
2. **Create New Report** from dashboard
3. **Add Computer Units** using the form interface
4. **Submit Report** (auto-accepted)
5. **Edit Reports** before admin review
6. **View History** of submitted reports

## System Architecture

### Models
- **Division**: Organizational units
- **CustomUser**: Extended Django User with role and division assignment
- **AssetReport**: Container for submission with metadata
- **ComputerUnit**: Individual computer asset details

### Apps
- **users**: User management and authentication
- **reports**: Asset reporting functionality
- **asset_reporting**: Main project configuration

### Database
- **SQLite**: For quick testing and development
- **Migrations**: Applied for all models

## Features Implementation

### Security
- Role-based permissions
- Division data isolation
- Authentication required for all features
- CSRF protection enabled

### Data Validation
- Form validation for all inputs
- Required field enforcement
- Data type validation
- Unique constraints where applicable

### User Experience
- Responsive design
- Clear status indicators
- Intuitive navigation
- Error handling and feedback

## Development Notes

### Customization
- Templates use Bootstrap 5 for styling
- Forms include comprehensive validation
- Admin interface customized for efficiency
- JavaScript for dynamic form interactions

### Scalability
- Modular app structure
- Database relationships optimized
- Pagination for large datasets
- Efficient queries implemented

## Future Enhancements

- Export functionality (Excel/PDF reports)
- Email notifications
- Advanced filtering and search
- Report analytics and dashboards
- Mobile app integration
- API endpoints for integration

## Support

For issues or questions:
1. Check Django documentation
2. Review admin panel for user management
3. Verify database connections
4. Check browser console for JavaScript errors

---

**PNP Asset Reporting System** - Efficient asset management for PNP divisions and offices.
