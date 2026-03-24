from django import forms
from .models import AssetReport, ComputerUnit

class ComputerUnitForm(forms.ModelForm):
    class Meta:
        model = ComputerUnit
        exclude = ['report', 'created_at', 'updated_at']
        widgets = {
            'other_pnp_is': forms.Textarea(attrs={'rows': 3, 'placeholder': 'List other PNP Information Systems or Applications...'}),
            'section': forms.TextInput(attrs={'placeholder': 'e.g., Records Section, Operations Division'}),
            'computer_type': forms.TextInput(attrs={'placeholder': 'e.g., Desktop, Laptop, Server'}),
            'computer_name': forms.TextInput(attrs={'placeholder': 'e.g., PNP-DESKTOP-001'}),
            'operating_system': forms.TextInput(attrs={'placeholder': 'e.g., Windows 10 Pro, Ubuntu 20.04'}),
            'pnp_certified_is': forms.TextInput(attrs={'placeholder': 'e.g., PNP RMS, PNP E-Blotter'}),
            'licensed_antivirus': forms.TextInput(attrs={'placeholder': 'e.g., Kaspersky, Norton, McAfee'}),
            'office_productivity': forms.TextInput(attrs={'placeholder': 'e.g., Microsoft Office 365, LibreOffice'}),
            'processor_series': forms.TextInput(attrs={'placeholder': 'e.g., Intel Core i5, AMD Ryzen 7'}),
            'processor_speed': forms.TextInput(attrs={'placeholder': 'e.g., 3.2 GHz, 2.8 GHz'}),
            'memory_frequency': forms.TextInput(attrs={'placeholder': 'e.g., 3200 MHz, 2666 MHz'}),
            'memory_capacity': forms.TextInput(attrs={'placeholder': 'e.g., 8GB, 16GB, 32GB'}),
            'hard_disk_connector': forms.TextInput(attrs={'placeholder': 'e.g., SATA, NVMe, SSD'}),
            'hard_disk_size': forms.TextInput(attrs={'placeholder': 'e.g., 500GB, 1TB, 2TB'}),
            'graphics_adapter': forms.TextInput(attrs={'placeholder': 'e.g., NVIDIA GTX 1660, AMD Radeon RX 580'}),
            'graphics_capacity': forms.TextInput(attrs={'placeholder': 'e.g., 4GB, 8GB, 12GB'}),
            'monitor_type': forms.TextInput(attrs={'placeholder': 'e.g., LED, LCD, OLED'}),
            'monitor_size': forms.TextInput(attrs={'placeholder': 'e.g., 21", 24", 27"'}),
            'year_acquired': forms.NumberInput(attrs={'placeholder': 'e.g., 2023, 2024'}),
            'issued_to': forms.TextInput(attrs={'placeholder': 'Name of personnel assigned to this unit'}),
            'viber_number': forms.TextInput(attrs={'placeholder': 'e.g., 09123456789'}),
            'status_remarks': forms.TextInput(attrs={'placeholder': 'e.g., Working, Needs Repair, For Replacement'}),
            'serial_number': forms.TextInput(attrs={'placeholder': 'e.g., SN123456789, ABC-DEF-123'}),
        }

ComputerUnitFormSet = forms.inlineformset_factory(
    AssetReport, 
    ComputerUnit,
    form=ComputerUnitForm,
    extra=1,
    min_num=1,
    validate_min=True,
    can_delete=True
)

class AssetReportForm(forms.ModelForm):
    class Meta:
        model = AssetReport
        fields = ['remarks']
        widgets = {
            'remarks': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Additional notes about this report...'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['remarks'].label = "Notes"
