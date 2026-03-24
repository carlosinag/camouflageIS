from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class AssetReport(models.Model):
    REPORT_STATUS = (
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
    )
    
    division = models.ForeignKey('users.Division', on_delete=models.CASCADE)
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_reports')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_reports')
    submission_date = models.DateTimeField(auto_now_add=True)
    review_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=REPORT_STATUS, default='pending')
    remarks = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-submission_date']
    
    def __str__(self):
        return f"Report by {self.division.name} - {self.submission_date.strftime('%Y-%m-%d')}"
    
    def mark_as_reviewed(self, reviewed_by_user):
        self.status = 'reviewed'
        self.reviewed_by = reviewed_by_user
        self.review_date = timezone.now()
        self.save()

class ComputerUnit(models.Model):
    ACQUISITION_TYPES = (
        ('purchase', 'Purchase'),
        ('donation', 'Donation'),
        ('transfer', 'Transfer'),
        ('other', 'Other'),
    )
    
    CYBEREASON_STATUS = (
        ('installed', 'Installed'),
        ('error', 'Installation Error'),
        ('not_installed', 'Not Installed'),
        ('pending', 'Pending Installation'),
    )
    
    report = models.ForeignKey(AssetReport, on_delete=models.CASCADE, related_name='computer_units')
    
    # Basic Information
    section = models.CharField(max_length=200)
    computer_type = models.CharField(max_length=100)
    computer_name = models.CharField(max_length=200)
    
    # PNP Standard Applications
    operating_system = models.CharField(max_length=200)
    pnp_certified_is = models.CharField(max_length=200, blank=True)
    licensed_antivirus = models.CharField(max_length=200, blank=True)
    office_productivity = models.CharField(max_length=200, blank=True)
    other_pnp_is = models.TextField(blank=True)
    
    # Hardware Specifications
    processor_series = models.CharField(max_length=200)
    processor_speed = models.CharField(max_length=100)
    memory_frequency = models.CharField(max_length=100)
    memory_capacity = models.CharField(max_length=100)
    hard_disk_connector = models.CharField(max_length=50)
    hard_disk_size = models.CharField(max_length=100)
    graphics_adapter = models.CharField(max_length=200, blank=True)
    graphics_capacity = models.CharField(max_length=100, blank=True)
    monitor_type = models.CharField(max_length=100)
    monitor_size = models.CharField(max_length=50)
    
    # Acquisition and Assignment
    acquisition_type = models.CharField(max_length=20, choices=ACQUISITION_TYPES)
    year_acquired = models.IntegerField()
    issued_to = models.CharField(max_length=200)
    viber_number = models.CharField(max_length=20, blank=True)
    
    # Status and Serial
    status_remarks = models.CharField(max_length=200)
    serial_number = models.CharField(max_length=200)
    cybereason_installation = models.CharField(max_length=20, choices=CYBEREASON_STATUS, default='not_installed')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['section', 'computer_name']
    
    def __str__(self):
        return f"{self.computer_name} - {self.section}"
