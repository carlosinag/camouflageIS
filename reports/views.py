from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse, HttpResponse
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import column_index_from_string
from datetime import datetime
from .models import AssetReport, ComputerUnit
from .forms import AssetReportForm, ComputerUnitFormSet

User = get_user_model()

@login_required
def dashboard(request):
    if request.user.is_admin:
        # Admin dashboard - see all reports
        pending_reports = AssetReport.objects.filter(status='pending').count()
        total_reports = AssetReport.objects.count()
        recent_reports = AssetReport.objects.all()[:10]
        
        context = {
            'pending_reports': pending_reports,
            'total_reports': total_reports,
            'recent_reports': recent_reports,
            'is_admin': True,
        }
    else:
        # Division user dashboard - see only their division's reports
        division_reports = AssetReport.objects.filter(division=request.user.division)
        pending_reports = division_reports.filter(status='pending').count()
        total_reports = division_reports.count()
        recent_reports = division_reports[:10]
        
        context = {
            'pending_reports': pending_reports,
            'total_reports': total_reports,
            'recent_reports': recent_reports,
            'is_admin': False,
            'division': request.user.division,
        }
    
    return render(request, 'reports/dashboard.html', context)

class ReportCreateView(LoginRequiredMixin, CreateView):
    model = AssetReport
    form_class = AssetReportForm
    template_name = 'reports/report_form.html'
    success_url = reverse_lazy('reports:dashboard')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = ComputerUnitFormSet(self.request.POST)
        else:
            context['formset'] = ComputerUnitFormSet()
        return context
    
    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        
        with transaction.atomic():
            form.instance.division = self.request.user.division
            form.instance.submitted_by = self.request.user
            form.save()
            
            if formset.is_valid():
                formset.instance = form.instance
                formset.save()
                messages.success(self.request, 'Report submitted successfully!')
            else:
                form.delete()
                return self.form_invalid(form)
        
        return super().form_valid(form)

class ReportUpdateView(LoginRequiredMixin, UpdateView):
    model = AssetReport
    form_class = AssetReportForm
    template_name = 'reports/report_form.html'
    success_url = reverse_lazy('reports:dashboard')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['formset'] = ComputerUnitFormSet(self.request.POST, instance=self.object)
        else:
            context['formset'] = ComputerUnitFormSet(instance=self.object)
        return context
    
    def get_queryset(self):
        if self.request.user.is_admin:
            return AssetReport.objects.all()
        else:
            return AssetReport.objects.filter(division=self.request.user.division)
    
    def form_valid(self, form):
        context = self.get_context_data()
        formset = context['formset']
        
        with transaction.atomic():
            form.save()
            
            if formset.is_valid():
                formset.save()
                messages.success(self.request, 'Report updated successfully!')
            else:
                return self.form_invalid(form)
        
        return super().form_valid(form)

class ReportDetailView(LoginRequiredMixin, DetailView):
    model = AssetReport
    template_name = 'reports/report_detail.html'
    context_object_name = 'report'
    
    def get_queryset(self):
        if self.request.user.is_admin:
            return AssetReport.objects.all()
        else:
            return AssetReport.objects.filter(division=self.request.user.division)

class ReportListView(LoginRequiredMixin, ListView):
    model = AssetReport
    template_name = 'reports/report_list.html'
    context_object_name = 'reports'
    paginate_by = 20
    
    def get_queryset(self):
        if self.request.user.is_admin:
            queryset = AssetReport.objects.all()
        else:
            queryset = AssetReport.objects.filter(division=self.request.user.division)
        
        status_filter = self.request.GET.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        
        return queryset.order_by('-submission_date')

@login_required
def mark_report_reviewed(request, pk):
    if not request.user.is_admin:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('reports:dashboard')
    
    report = get_object_or_404(AssetReport, pk=pk)
    report.mark_as_reviewed(request.user)
    messages.success(request, f'Report by {report.division.name} marked as reviewed.')
    
    return redirect('reports:report_detail', pk=pk)

@login_required
def reviewed_reports(request):
    if not request.user.is_admin:
        messages.error(request, 'You do not have permission to view this page.')
        return redirect('reports:dashboard')
    
    reviewed_reports = AssetReport.objects.filter(status='reviewed').order_by('-review_date')
    
    # Apply filters
    division_filter = request.GET.get('division')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if division_filter:
        reviewed_reports = reviewed_reports.filter(division_id=division_filter)
    
    if date_from:
        reviewed_reports = reviewed_reports.filter(review_date__gte=date_from)
    
    if date_to:
        reviewed_reports = reviewed_reports.filter(review_date__lte=date_to)
    
    # Get all divisions for filter dropdown
    from users.models import Division
    divisions = Division.objects.all()
    
    context = {
        'reviewed_reports': reviewed_reports,
        'divisions': divisions,
    }
    
    return render(request, 'reports/reviewed_reports.html', context)

@login_required
def export_reviewed_reports_excel(request):
    if not request.user.is_admin:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('reports:dashboard')
    
    reviewed_reports = AssetReport.objects.filter(status='reviewed').order_by('-review_date')
    
    # Create a new Excel workbook
    wb = openpyxl.Workbook()
    
    # Remove default sheet and create sheets
    wb.remove(wb.active)
    
    # Create Summary Sheet
    ws_summary = wb.create_sheet("Summary")
    
    # Define styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    report_header_font = Font(bold=True, color="000000", size=12)
    report_header_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    
    # Summary Headers
    summary_headers = [
        "Report ID", "Division", "Submitted By", "Submission Date", 
        "Reviewed By", "Review Date", "Status", "Remarks", "Computer Units Count"
    ]
    
    for col_num, header in enumerate(summary_headers, 1):
        cell = ws_summary.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Summary Data
    row_num = 2
    for report in reviewed_reports:
        ws_summary.cell(row=row_num, column=1, value=report.pk)
        ws_summary.cell(row=row_num, column=2, value=report.division.name)
        ws_summary.cell(row=row_num, column=3, value=report.submitted_by.get_full_name() or report.submitted_by.username)
        ws_summary.cell(row=row_num, column=4, value=report.submission_date.strftime("%Y-%m-%d %H:%M"))
        ws_summary.cell(row=row_num, column=5, value=report.reviewed_by.get_full_name() or report.reviewed_by.username if report.reviewed_by else "")
        ws_summary.cell(row=row_num, column=6, value=report.review_date.strftime("%Y-%m-%d %H:%M") if report.review_date else "")
        ws_summary.cell(row=row_num, column=7, value=report.get_status_display())
        ws_summary.cell(row=row_num, column=8, value=report.remarks)
        ws_summary.cell(row=row_num, column=9, value=report.computer_units.count())
        row_num += 1
    
    # Auto-adjust summary sheet columns
    for column in ws_summary.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws_summary.column_dimensions[column_letter].width = adjusted_width
    
    # Create Detailed Computer Units Sheet
    ws_details = wb.create_sheet("Computer Units Details")
    
    # Detailed Headers
    detail_headers = [
        "Report ID", "Division", "Section", "Computer Name", "Computer Type", "Serial Number",
        "Operating System", "PNP Certified IS", "Licensed Antivirus", "Office Productivity", "Other PNP IS",
        "Processor Series", "Processor Speed", "Memory Capacity", "Memory Frequency",
        "Hard Disk Size", "Hard Disk Connector", "Graphics Adapter", "Graphics Capacity",
        "Monitor Type", "Monitor Size", "Acquisition Type", "Year Acquired", "Issued To",
        "Viber Number", "Status Remarks", "CyberReason Installation", "Submission Date", "Review Date"
    ]
    
    for col_num, header in enumerate(detail_headers, 1):
        cell = ws_details.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Detailed Data
    detail_row_num = 2
    current_report_id = None
    
    for report in reviewed_reports:
        for unit in report.computer_units.all():
            # Add report header if it's a new report
            if current_report_id != report.pk:
                if detail_row_num > 2:  # Add spacing between reports
                    detail_row_num += 1
                
                # Report header row
                header_cell = ws_details.cell(row=detail_row_num, column=1, 
                                            value=f"Report #{report.pk} - {report.division.name} - Reviewed by {report.reviewed_by.get_full_name() or report.reviewed_by.username if report.reviewed_by else 'N/A'}")
                header_cell.font = report_header_font
                header_cell.fill = report_header_fill
                ws_details.merge_cells(start_row=detail_row_num, start_column=1, 
                                    end_row=detail_row_num, end_column=len(detail_headers))
                detail_row_num += 1
                current_report_id = report.pk
            
            # Computer unit data
            ws_details.cell(row=detail_row_num, column=1, value=report.pk)
            ws_details.cell(row=detail_row_num, column=2, value=report.division.name)
            ws_details.cell(row=detail_row_num, column=3, value=unit.section)
            ws_details.cell(row=detail_row_num, column=4, value=unit.computer_name)
            ws_details.cell(row=detail_row_num, column=5, value=unit.computer_type)
            ws_details.cell(row=detail_row_num, column=6, value=unit.serial_number)
            ws_details.cell(row=detail_row_num, column=7, value=unit.operating_system)
            ws_details.cell(row=detail_row_num, column=8, value=unit.pnp_certified_is)
            ws_details.cell(row=detail_row_num, column=9, value=unit.licensed_antivirus)
            ws_details.cell(row=detail_row_num, column=10, value=unit.office_productivity)
            ws_details.cell(row=detail_row_num, column=11, value=unit.other_pnp_is)
            ws_details.cell(row=detail_row_num, column=12, value=unit.processor_series)
            ws_details.cell(row=detail_row_num, column=13, value=unit.processor_speed)
            ws_details.cell(row=detail_row_num, column=14, value=unit.memory_capacity)
            ws_details.cell(row=detail_row_num, column=15, value=unit.memory_frequency)
            ws_details.cell(row=detail_row_num, column=16, value=unit.hard_disk_size)
            ws_details.cell(row=detail_row_num, column=17, value=unit.hard_disk_connector)
            ws_details.cell(row=detail_row_num, column=18, value=unit.graphics_adapter)
            ws_details.cell(row=detail_row_num, column=19, value=unit.graphics_capacity)
            ws_details.cell(row=detail_row_num, column=20, value=unit.monitor_type)
            ws_details.cell(row=detail_row_num, column=21, value=unit.monitor_size)
            ws_details.cell(row=detail_row_num, column=22, value=unit.get_acquisition_type_display())
            ws_details.cell(row=detail_row_num, column=23, value=unit.year_acquired)
            ws_details.cell(row=detail_row_num, column=24, value=unit.issued_to)
            ws_details.cell(row=detail_row_num, column=25, value=unit.viber_number)
            ws_details.cell(row=detail_row_num, column=26, value=unit.status_remarks)
            ws_details.cell(row=detail_row_num, column=27, value=unit.get_cybereason_installation_display())
            ws_details.cell(row=detail_row_num, column=28, value=report.submission_date.strftime("%Y-%m-%d %H:%M"))
            ws_details.cell(row=detail_row_num, column=29, value=report.review_date.strftime("%Y-%m-%d %H:%M") if report.review_date else "")
            detail_row_num += 1
    
    # Auto-adjust detail sheet columns
    for column in ws_details.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws_details.column_dimensions[column_letter].width = adjusted_width
    
    # Create response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="reviewed_reports_detailed_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    
    wb.save(response)
    return response

@login_required
def export_selected_reports_excel(request):
    if not request.user.is_admin:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('reports:dashboard')
    
    if request.method != 'POST':
        return redirect('reports:reviewed_reports')
    
    # Get selected report IDs
    selected_reports_ids = request.POST.get('selected_reports', '')
    if not selected_reports_ids:
        messages.error(request, 'No reports selected for export.')
        return redirect('reports:reviewed_reports')
    
    # Convert string of IDs to list
    report_ids = [int(id.strip()) for id in selected_reports_ids.split(',') if id.strip().isdigit()]
    
    # Get selected reports
    reviewed_reports = AssetReport.objects.filter(pk__in=report_ids, status='reviewed').order_by('-review_date')
    
    if not reviewed_reports.exists():
        messages.error(request, 'No valid reviewed reports found for export.')
        return redirect('reports:reviewed_reports')
    
    # Create a new Excel workbook
    wb = openpyxl.Workbook()
    
    # Remove default sheet and create sheets
    wb.remove(wb.active)
    
    # Create Summary Sheet
    ws_summary = wb.create_sheet("Summary")
    
    # Define styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    report_header_font = Font(bold=True, color="000000", size=12)
    report_header_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    
    # Summary Headers
    summary_headers = [
        "Report ID", "Division", "Submitted By", "Submission Date", 
        "Reviewed By", "Review Date", "Status", "Remarks", "Computer Units Count"
    ]
    
    for col_num, header in enumerate(summary_headers, 1):
        cell = ws_summary.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Summary Data
    row_num = 2
    for report in reviewed_reports:
        ws_summary.cell(row=row_num, column=1, value=report.pk)
        ws_summary.cell(row=row_num, column=2, value=report.division.name)
        ws_summary.cell(row=row_num, column=3, value=report.submitted_by.get_full_name() or report.submitted_by.username)
        ws_summary.cell(row=row_num, column=4, value=report.submission_date.strftime("%Y-%m-%d %H:%M"))
        ws_summary.cell(row=row_num, column=5, value=report.reviewed_by.get_full_name() or report.reviewed_by.username if report.reviewed_by else "")
        ws_summary.cell(row=row_num, column=6, value=report.review_date.strftime("%Y-%m-%d %H:%M") if report.review_date else "")
        ws_summary.cell(row=row_num, column=7, value=report.get_status_display())
        ws_summary.cell(row=row_num, column=8, value=report.remarks)
        ws_summary.cell(row=row_num, column=9, value=report.computer_units.count())
        row_num += 1
    
    # Auto-adjust summary sheet columns
    for column in ws_summary.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws_summary.column_dimensions[column_letter].width = adjusted_width
    
    # Create Detailed Computer Units Sheet
    ws_details = wb.create_sheet("Computer Units Details")
    
    # Detailed Headers
    detail_headers = [
        "Report ID", "Division", "Section", "Computer Name", "Computer Type", "Serial Number",
        "Operating System", "PNP Certified IS", "Licensed Antivirus", "Office Productivity", "Other PNP IS",
        "Processor Series", "Processor Speed", "Memory Capacity", "Memory Frequency",
        "Hard Disk Size", "Hard Disk Connector", "Graphics Adapter", "Graphics Capacity",
        "Monitor Type", "Monitor Size", "Acquisition Type", "Year Acquired", "Issued To",
        "Viber Number", "Status Remarks", "CyberReason Installation", "Submission Date", "Review Date"
    ]
    
    for col_num, header in enumerate(detail_headers, 1):
        cell = ws_details.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Detailed Data
    detail_row_num = 2
    current_report_id = None
    
    for report in reviewed_reports:
        for unit in report.computer_units.all():
            # Add report header if it's a new report
            if current_report_id != report.pk:
                if detail_row_num > 2:  # Add spacing between reports
                    detail_row_num += 1
                
                # Report header row
                header_cell = ws_details.cell(row=detail_row_num, column=1, 
                                            value=f"Report #{report.pk} - {report.division.name} - Reviewed by {report.reviewed_by.get_full_name() or report.reviewed_by.username if report.reviewed_by else 'N/A'}")
                header_cell.font = report_header_font
                header_cell.fill = report_header_fill
                ws_details.merge_cells(start_row=detail_row_num, start_column=1, 
                                    end_row=detail_row_num, end_column=len(detail_headers))
                detail_row_num += 1
                current_report_id = report.pk
            
            # Computer unit data
            ws_details.cell(row=detail_row_num, column=1, value=report.pk)
            ws_details.cell(row=detail_row_num, column=2, value=report.division.name)
            ws_details.cell(row=detail_row_num, column=3, value=unit.section)
            ws_details.cell(row=detail_row_num, column=4, value=unit.computer_name)
            ws_details.cell(row=detail_row_num, column=5, value=unit.computer_type)
            ws_details.cell(row=detail_row_num, column=6, value=unit.serial_number)
            ws_details.cell(row=detail_row_num, column=7, value=unit.operating_system)
            ws_details.cell(row=detail_row_num, column=8, value=unit.pnp_certified_is)
            ws_details.cell(row=detail_row_num, column=9, value=unit.licensed_antivirus)
            ws_details.cell(row=detail_row_num, column=10, value=unit.office_productivity)
            ws_details.cell(row=detail_row_num, column=11, value=unit.other_pnp_is)
            ws_details.cell(row=detail_row_num, column=12, value=unit.processor_series)
            ws_details.cell(row=detail_row_num, column=13, value=unit.processor_speed)
            ws_details.cell(row=detail_row_num, column=14, value=unit.memory_capacity)
            ws_details.cell(row=detail_row_num, column=15, value=unit.memory_frequency)
            ws_details.cell(row=detail_row_num, column=16, value=unit.hard_disk_size)
            ws_details.cell(row=detail_row_num, column=17, value=unit.hard_disk_connector)
            ws_details.cell(row=detail_row_num, column=18, value=unit.graphics_adapter)
            ws_details.cell(row=detail_row_num, column=19, value=unit.graphics_capacity)
            ws_details.cell(row=detail_row_num, column=20, value=unit.monitor_type)
            ws_details.cell(row=detail_row_num, column=21, value=unit.monitor_size)
            ws_details.cell(row=detail_row_num, column=22, value=unit.get_acquisition_type_display())
            ws_details.cell(row=detail_row_num, column=23, value=unit.year_acquired)
            ws_details.cell(row=detail_row_num, column=24, value=unit.issued_to)
            ws_details.cell(row=detail_row_num, column=25, value=unit.viber_number)
            ws_details.cell(row=detail_row_num, column=26, value=unit.status_remarks)
            ws_details.cell(row=detail_row_num, column=27, value=unit.get_cybereason_installation_display())
            ws_details.cell(row=detail_row_num, column=28, value=report.submission_date.strftime("%Y-%m-%d %H:%M"))
            ws_details.cell(row=detail_row_num, column=29, value=report.review_date.strftime("%Y-%m-%d %H:%M") if report.review_date else "")
            detail_row_num += 1
    
    # Auto-adjust detail sheet columns
    for column in ws_details.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws_details.column_dimensions[column_letter].width = adjusted_width
    
    # Create response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="selected_reviewed_reports_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    
    wb.save(response)
    return response

@login_required
def export_single_report_excel(request, pk):
    if not request.user.is_admin:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('reports:dashboard')
    
    # Get the specific report
    report = get_object_or_404(AssetReport, pk=pk)
    
    if report.status != 'reviewed':
        messages.error(request, 'Only reviewed reports can be exported.')
        return redirect('reports:report_detail', pk=pk)
    
    # Create a new Excel workbook
    wb = openpyxl.Workbook()
    
    # Remove default sheet and create detailed sheet
    wb.remove(wb.active)
    
    # Create Detailed Computer Units Sheet only
    ws_details = wb.create_sheet("Computer Units Details")
    
    # Define styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    report_header_font = Font(bold=True, color="000000", size=14)
    report_header_fill = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    
    # Report title in details sheet
    title_cell_details = ws_details.cell(row=1, column=1, 
                                        value=f"Report #{report.pk} - {report.division.name} - Computer Units Details")
    title_cell_details.font = report_header_font
    title_cell_details.fill = report_header_fill
    ws_details.merge_cells(start_row=1, start_column=1, end_row=1, end_column=29)
    
    # Detailed Headers
    detail_headers = [
        "Report ID", "Division", "Section", "Computer Name", "Computer Type", "Serial Number",
        "Operating System", "PNP Certified IS", "Licensed Antivirus", "Office Productivity", "Other PNP IS",
        "Processor Series", "Processor Speed", "Memory Capacity", "Memory Frequency",
        "Hard Disk Size", "Hard Disk Connector", "Graphics Adapter", "Graphics Capacity",
        "Monitor Type", "Monitor Size", "Acquisition Type", "Year Acquired", "Issued To",
        "Viber Number", "Status Remarks", "CyberReason Installation", "Submission Date", "Review Date"
    ]
    
    for col_num, header in enumerate(detail_headers, 1):
        cell = ws_details.cell(row=3, column=col_num, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Detailed Data
    detail_row_num = 4
    
    for unit in report.computer_units.all():
        # Computer unit data
        ws_details.cell(row=detail_row_num, column=1, value=report.pk)
        ws_details.cell(row=detail_row_num, column=2, value=report.division.name)
        ws_details.cell(row=detail_row_num, column=3, value=unit.section)
        ws_details.cell(row=detail_row_num, column=4, value=unit.computer_name)
        ws_details.cell(row=detail_row_num, column=5, value=unit.computer_type)
        ws_details.cell(row=detail_row_num, column=6, value=unit.serial_number)
        ws_details.cell(row=detail_row_num, column=7, value=unit.operating_system)
        ws_details.cell(row=detail_row_num, column=8, value=unit.pnp_certified_is)
        ws_details.cell(row=detail_row_num, column=9, value=unit.licensed_antivirus)
        ws_details.cell(row=detail_row_num, column=10, value=unit.office_productivity)
        ws_details.cell(row=detail_row_num, column=11, value=unit.other_pnp_is)
        ws_details.cell(row=detail_row_num, column=12, value=unit.processor_series)
        ws_details.cell(row=detail_row_num, column=13, value=unit.processor_speed)
        ws_details.cell(row=detail_row_num, column=14, value=unit.memory_capacity)
        ws_details.cell(row=detail_row_num, column=15, value=unit.memory_frequency)
        ws_details.cell(row=detail_row_num, column=16, value=unit.hard_disk_size)
        ws_details.cell(row=detail_row_num, column=17, value=unit.hard_disk_connector)
        ws_details.cell(row=detail_row_num, column=18, value=unit.graphics_adapter)
        ws_details.cell(row=detail_row_num, column=19, value=unit.graphics_capacity)
        ws_details.cell(row=detail_row_num, column=20, value=unit.monitor_type)
        ws_details.cell(row=detail_row_num, column=21, value=unit.monitor_size)
        ws_details.cell(row=detail_row_num, column=22, value=unit.get_acquisition_type_display())
        ws_details.cell(row=detail_row_num, column=23, value=unit.year_acquired)
        ws_details.cell(row=detail_row_num, column=24, value=unit.issued_to)
        ws_details.cell(row=detail_row_num, column=25, value=unit.viber_number)
        ws_details.cell(row=detail_row_num, column=26, value=unit.status_remarks)
        ws_details.cell(row=detail_row_num, column=27, value=unit.get_cybereason_installation_display())
        ws_details.cell(row=detail_row_num, column=28, value=report.submission_date.strftime("%Y-%m-%d %H:%M"))
        ws_details.cell(row=detail_row_num, column=29, value=report.review_date.strftime("%Y-%m-%d %H:%M") if report.review_date else "")
        detail_row_num += 1
    
    # Auto-adjust detail sheet columns
    for column_letter in ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z', 'AA', 'AB', 'AC']:
        max_length = 0
        for row in range(1, ws_details.max_row + 1):
            cell = ws_details.cell(row=row, column=column_index_from_string(column_letter))
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws_details.column_dimensions[column_letter].width = adjusted_width
    
    # Create response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="report_{report.division.name}_{report.pk}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    
    wb.save(response)
    return response
