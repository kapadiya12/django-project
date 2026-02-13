from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Property
from .models import Profile

from .models import Inquiry

# ================= REGISTER FORM =================

class RegisterForm(UserCreationForm):

    ROLE_CHOICES = [
        ('', 'Select Account Type'),
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
    ]

    username = forms.CharField(
    min_length=4,
    max_length=20,
    required=True,
    widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'placeholder': 'Username',
            'pattern': '[A-Za-z0-9]{4,20}',
            'title': '4–20 letters and numbers only'
        }
    )
)


    email = forms.EmailField(
    required=True,
    widget=forms.EmailInput(
        attrs={
            'class': 'form-control',
            'placeholder': 'Email',
            'title': 'Enter valid email address'
        }
    )
)


    phone = forms.CharField(
    min_length=10,
    max_length=10,
    required=True,
    widget=forms.TextInput(
        attrs={
            'class': 'form-control',
            'placeholder': 'Phone Number',
            'pattern': '[0-9]{10}',
            'title': 'Enter 10 digit number'
        }
    )
)


    role = forms.ChoiceField(
    choices=Profile.ROLE_CHOICES,
    widget=forms.RadioSelect
)

    password1 = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Min 8 chars, 1 number, 1 symbol'
            }
        )
    )

    password2 = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Re-enter Password'
            }
        )
    )


    class Meta:

        model = User

        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]


    # Username Validation
    def clean_username(self):

        username = self.cleaned_data.get('username')

        if not username.isalnum():
            raise forms.ValidationError("Username must contain letters and numbers only.")

        return username


    # Phone Validation
    def clean_phone(self):

        phone = self.cleaned_data.get('phone')

        if not phone.isdigit():
            raise forms.ValidationError("Phone must contain only numbers.")

        if len(phone) != 10:
            raise forms.ValidationError("Phone must be exactly 10 digits.")

        return phone


    # Role Validation
    def clean_role(self):

        role = self.cleaned_data.get('role')

        if role == '':
            raise forms.ValidationError("Please select account type.")

        return role



# ================= LOGIN FORM =================

class LoginForm(AuthenticationForm):

    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Username'
            }
        )
    )

    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Password'
            }
        )
    )
# ================= PROPERTY FORM =================
from django import forms
from .models import Property


class PropertyForm(forms.ModelForm):

    class Meta:

        model = Property

        fields = [
            'title',
            'city',
            'area',
            'price',
            'property_type',
            'status',
            'bedrooms',
            'bathrooms',
            'image',
            'description',
        ]

        widgets = {

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter property title'
            }),

            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter city (Delhi, Mumbai...)'
            }),

            'area': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter area/locality'
            }),

          
            'property_type': forms.Select(attrs={
                'class': 'form-control'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price',
                'min': '0',
                'max': '1000000000',   # 1 Billion
                'step': '0.01'
            }),

            'bedrooms': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '1000',
                'step': '1'
            }),

            'bathrooms': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'max': '1000',
                'step': '1'
            }),


            
            'image': forms.FileInput(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Write property description...'
            }),
        }


# ================= INQUIRY FORM =================

class InquiryForm(forms.ModelForm):

    class Meta:

        model = Inquiry

        fields = ['name', 'email', 'phone', 'message']

        widgets = {

            'name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Your Full Name'
                }
            ),

            'email': forms.EmailInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Your Email Address'
                }
            ),

            'phone': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Mobile Number'
                }
            ),

            'message': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Write your message...'
                }
            ),
        }
