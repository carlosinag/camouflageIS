from django.contrib import admin
from .models import AssetReport, ComputerUnit

class ComputerUnitInline(admin.TabularInline):
    model = ComputerUnit
    extra = 1
    fields = [
        'section', 'computer_type', 'computer_name', 'operating_system',
        'processor_series', 'memory_capacity', 'hard_disk_size',
        'acquisition_type', 'year_acquired', 'issued_to', 'status_remarks'
    ]

@admin.register(AssetReport)
class AssetReportAdmin(admin.ModelAdmin):
    list_display = ['division', 'submitted_by', 'submission_date', 'status', 'reviewed_by']
    list_filter = ['status', 'division', 'submission_date']
    search_fields = ['division__name', 'submitted_by__username']
    readonly_fields = ['submission_date', 'review_date']
    inlines = [ComputerUnitInline]
    
    actions = ['mark_as_reviewed']
    
    def mark_as_reviewed(self, request, queryset):
        for report in queryset:
            report.mark_as_reviewed(request.user)
        self.message_user(request, f"{queryset.count()} reports marked as reviewed.")
    mark_as_reviewed.short_description = "Mark selected reports as reviewed"

@admin.register(ComputerUnit)
class ComputerUnitAdmin(admin.ModelAdmin):
    list_display = [
        'computer_name', 'section', 'report', 'acquisition_type', 
        'year_acquired', 'issued_to', 'cybereason_installation'
    ]
    list_filter = [
        'acquisition_type', 'cybereason_installation', 'report__division',
        'report__status', 'year_acquired'
    ]
    search_fields = [
        'computer_name', 'section', 'issued_to', 'serial_number',
        'report__division__name'
    ]
    readonly_fields = ['created_at', 'updated_at']
