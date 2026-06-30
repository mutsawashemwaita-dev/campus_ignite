from django import forms
from .models import CustomUser, Role


class CustomLoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter your password'})
    )

    def clean(self):
        from django.contrib.auth import authenticate
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        if username and password:
            self.user = authenticate(username=username, password=password)
            if not self.user:
                raise forms.ValidationError('Invalid username or password.')
        return cleaned_data

    def get_user(self):
        return getattr(self, 'user', None)


class AddUserForm(forms.Form):
    """Form to add a new user to the system."""
    first_name = forms.CharField(
        label='First Name',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'})
    )
    last_name = forms.CharField(
        label='Last Name',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'})
    )
    username = forms.CharField(
        label='Username',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username (used to log in)'})
    )
    email = forms.EmailField(
        label='Email Address',
        required=False,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'})
    )
    phone = forms.CharField(
        label='Phone Number',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'})
    )
    role_name = forms.CharField(
        label='Role',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. pastor, cell_leader, facilitator, leadership, admin'
        }),
        help_text='Enter one of: pastor, cell_leader, facilitator, leadership, admin'
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Set a password'}),
        min_length=4,
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Repeat password'})
    )

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError(f'Username "{username}" is already taken.')
        return username

    def clean_role_name(self):
        role_name = self.cleaned_data.get('role_name', '').strip().lower()
        valid_roles = [Role.ADMIN, Role.PASTOR, Role.CELL_LEADER, Role.FACILITATOR, Role.LEADERSHIP]
        if role_name not in valid_roles:
            raise forms.ValidationError(
                f'Invalid role. Choose from: {", ".join(valid_roles)}'
            )
        return role_name

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password')
        p2 = cleaned_data.get('confirm_password')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data

    def save(self):
        data = self.cleaned_data
        role, _ = Role.objects.get_or_create(name=data['role_name'])
        user = CustomUser.objects.create_user(
            username=data['username'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            role=role,
        )
        return user


class EditUserForm(forms.ModelForm):
    """Edit an existing user's details."""
    role_name = forms.CharField(
        label='Role',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'pastor, cell_leader, facilitator, leadership, admin'
        }),
        help_text='Enter one of: pastor, cell_leader, facilitator, leadership, admin'
    )
    new_password = forms.CharField(
        label='New Password',
        required=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Leave blank to keep current password'})
    )

    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control'}),
            'phone':      forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.role:
            self.fields['role_name'].initial = self.instance.role.name

    def clean_role_name(self):
        role_name = self.cleaned_data.get('role_name', '').strip().lower()
        valid_roles = [Role.ADMIN, Role.PASTOR, Role.CELL_LEADER, Role.FACILITATOR, Role.LEADERSHIP]
        if role_name not in valid_roles:
            raise forms.ValidationError(f'Choose from: {", ".join(valid_roles)}')
        return role_name

    def save(self, commit=True):
        user = super().save(commit=False)
        role, _ = Role.objects.get_or_create(name=self.cleaned_data['role_name'])
        user.role = role
        new_pw = self.cleaned_data.get('new_password')
        if new_pw:
            user.set_password(new_pw)
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone', 'bio', 'photo']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}),
            'last_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}),
            'email':      forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email address'}),
            'phone':      forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number'}),
            'bio':        forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Short bio...'}),
            'photo':      forms.FileInput(attrs={'class': 'form-control'}),
        }
