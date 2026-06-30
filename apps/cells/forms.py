from django import forms
from .models import Cell, CellMeetingReport, CellEvent, ConsolidatedCellReport


class CellForm(forms.ModelForm):
    facilitator_username = forms.CharField(
        label='Facilitator Username',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Type facilitator username'}),
    )
    second_in_cmd_username = forms.CharField(
        label='2IC Username',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Type 2IC username (optional)'}),
    )
    cell_type_name = forms.CharField(
        label='Cell Type',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Freshman Cell, Ladies Cell, Graduate Cell'}),
    )

    DAY_CHOICES = [
        ('Monday','Monday'),('Tuesday','Tuesday'),('Wednesday','Wednesday'),
        ('Thursday','Thursday'),('Friday','Friday'),('Saturday','Saturday'),('Sunday','Sunday'),
    ]
    meeting_day = forms.CharField(
        label='Meeting Day',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Monday, Tuesday...'}),
    )

    class Meta:
        model = Cell
        fields = ['name', 'venue', 'meeting_time']
        widgets = {
            'name':         forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cell name'}),
            'venue':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Meeting venue'}),
            'meeting_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }

    def clean_facilitator_username(self):
        from apps.accounts.models import CustomUser
        username = self.cleaned_data.get('facilitator_username')
        try:
            return CustomUser.objects.get(username=username)
        except CustomUser.DoesNotExist:
            raise forms.ValidationError(f'No user found with username "{username}".')

    def clean_second_in_cmd_username(self):
        from apps.accounts.models import CustomUser
        username = self.cleaned_data.get('second_in_cmd_username')
        if not username:
            return None
        try:
            return CustomUser.objects.get(username=username)
        except CustomUser.DoesNotExist:
            raise forms.ValidationError(f'No user found with username "{username}".')

    def clean_cell_type_name(self):
        from .models import CellType
        name = self.cleaned_data.get('cell_type_name')
        cell_type, _ = CellType.objects.get_or_create(name=name)
        return cell_type

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.facilitator    = self.cleaned_data['facilitator_username']
        instance.second_in_cmd  = self.cleaned_data['second_in_cmd_username']
        instance.cell_type      = self.cleaned_data['cell_type_name']
        instance.meeting_day    = self.cleaned_data['meeting_day']
        if commit:
            instance.save()
        return instance


class CellMeetingReportForm(forms.ModelForm):
    facilitated_by_username = forms.CharField(
        label='Facilitated By (Username)',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Type the username of who facilitated'}),
    )

    class Meta:
        model = CellMeetingReport
        fields = ['date', 'time_started', 'time_ended', 'head_count',
                  'summary', 'went_wrong', 'went_right', 'highlights']
        widgets = {
            'date':         forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'time_started': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'time_ended':   forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'head_count':   forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Number of people present'}),
            'summary':      forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Brief summary of the cell meeting...'}),
            'went_wrong':   forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What challenges did you face?'}),
            'went_right':   forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What went well?'}),
            'highlights':   forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Key highlights and testimonies...'}),
        }

    def clean_facilitated_by_username(self):
        from apps.accounts.models import CustomUser
        username = self.cleaned_data.get('facilitated_by_username')
        try:
            return CustomUser.objects.get(username=username)
        except CustomUser.DoesNotExist:
            raise forms.ValidationError(f'No user found with username "{username}".')

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.facilitated_by = self.cleaned_data['facilitated_by_username']
        if commit:
            instance.save()
        return instance


class CellEventForm(forms.ModelForm):
    class Meta:
        model = CellEvent
        fields = ['title', 'description', 'event_date', 'event_time']
        widgets = {
            'title':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Event title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Event description (optional)'}),
            'event_date':  forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'event_time':  forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


class ConsolidatedReportForm(forms.Form):
    period_start = forms.DateField(
        label='Period From',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    period_end = forms.DateField(
        label='Period To',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    cell_names = forms.CharField(
        label='Cells Included',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Type cell names separated by commas, e.g. Cell A, Cell B'
        }),
        help_text='Separate multiple cell names with commas',
    )
    summary = forms.CharField(
        label='Overall Summary',
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 6,
            'placeholder': 'Write the overall consolidated summary of all cells for this period...'
        }),
    )
    total_headcount = forms.IntegerField(
        label='Combined Total Headcount',
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Total across all cells'}),
    )
    highlights = forms.CharField(
        label='Overall Highlights',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 3,
            'placeholder': 'Key highlights across all cells...'
        }),
    )
    challenges = forms.CharField(
        label='Challenges Faced',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control', 'rows': 3,
            'placeholder': 'Key challenges or areas for improvement...'
        }),
    )
