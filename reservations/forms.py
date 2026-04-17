from django import forms


class FlightSearchForm(forms.Form):
    origin = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Delhi, Mumbai, London...',
            'class': 'form-control-custom',
            'id': 'id_origin',
            'list': 'city-suggestions',
            'autocomplete': 'off',
        })
    )
    destination = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'e.g. Goa, Bangalore, Dubai...',
            'class': 'form-control-custom',
            'id': 'id_destination',
            'list': 'city-suggestions',
            'autocomplete': 'off',
        })
    )
    date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control-custom',
            'id': 'id_date',
        })
    )


class BookingForm(forms.Form):
    SEAT_CLASS_CHOICES = [
        ('economy', 'Economy'),
        ('business', 'Business'),
        ('first', 'First Class'),
    ]

    seat_class = forms.ChoiceField(
        choices=SEAT_CLASS_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-control-custom',
            'id': 'id_seat_class',
        })
    )
    num_passengers = forms.IntegerField(
        min_value=1,
        max_value=9,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control-custom',
            'id': 'id_num_passengers',
            'min': '1',
            'max': '9',
        })
    )
    special_requests = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control-custom',
            'placeholder': 'Any special requirements? (wheelchair, meal preferences, etc.)',
            'rows': 3,
            'id': 'id_special_requests',
        })
    )

    def __init__(self, *args, **kwargs):
        # Accept and discard is_international — passport validation is handled in JS/view
        kwargs.pop('is_international', None)
        super().__init__(*args, **kwargs)


from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.NumberInput(attrs={
                'class': 'form-control-custom',
                'min': '1',
                'max': '5',
                'id': 'id_rating',
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control-custom',
                'placeholder': 'Share your experience (optional)',
                'rows': 3,
                'id': 'id_comment',
            }),
        }
