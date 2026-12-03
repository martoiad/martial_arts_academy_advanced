from django import forms

from training.models import TrainingSession


class TrainingSessionForm(forms.ModelForm):
    class Meta:
        model = TrainingSession
        exclude = ['attendees', 'instructor']

        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(
                attrs={'placeholder': 'Describe the training session'}
            ),
        }

        labels = {
            'title': 'Session Title',
            'martial_art': 'Martial Art',
            'start_time': 'Start Time',
            'end_time': 'End Time',
        }

        help_texts = {
            'capacity': 'Maximum number of students who can attend.',
        }

    def clean(self):
        cleaned_data = super().clean()

        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        capacity = cleaned_data.get('capacity')

        if start_time and end_time and end_time <= start_time:
            self.add_error(
                'end_time',
                'End time must be later than start time.'
            )

        if self.instance.pk and capacity is not None:
            if capacity < self.instance.attendees.count():
                self.add_error(
                    'capacity',
                    'Capacity cannot be lower than the number of registered attendees.'
                )

        return cleaned_data


class TrainingSessionEditForm(TrainingSessionForm):
    class Meta(TrainingSessionForm.Meta):
        exclude = ['attendees']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['instructor'].disabled = True