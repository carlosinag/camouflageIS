from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, Division

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    role = forms.ChoiceField(choices=CustomUser.USER_ROLES, required=True, initial='division')
    division_name = forms.CharField(max_length=200, required=False, help_text="Enter division name for division users")
    phone_number = forms.CharField(max_length=20, required=False)
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'division_name', 'phone_number', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If editing an existing user with a division, pre-fill the division name
        if self.instance and self.instance.division:
            self.fields['division_name'].initial = self.instance.division.name
    
    def clean_division_name(self):
        division_name = self.cleaned_data.get('division_name')
        role = self.cleaned_data.get('role')
        
        if role == 'division' and not division_name:
            raise forms.ValidationError('Division name is required for division users.')
        
        return division_name
    
    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        division_name = cleaned_data.get('division_name')
        
        if role == 'division' and not division_name:
            raise forms.ValidationError('Division name is required for division users.')
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data.get('role')
        division_name = self.cleaned_data.get('division_name')
        
        if role == 'division' and division_name:
            # Get or create division
            division, created = Division.objects.get_or_create(
                name=division_name.strip(),
                defaults={'code': division_name.strip().upper()[:20]}
            )
            user.division = division
        else:
            user.division = None
        
        if commit:
            user.save()
        
        return user
