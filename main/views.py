from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import PropertyForm
from .forms import InquiryForm
from django.shortcuts import render, redirect, get_object_or_404

from .models import Property
from .forms import RegisterForm, LoginForm


# ================= HOME =================

def home(request):

    properties = Property.objects.filter(
        approved=True
    ).order_by('-created_at')[:6]   # Only 6

    return render(request, 'main/home.html', {
        'properties': properties
    })


# ================= SIGNUP =================

def signup_view(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            # Save Email
            user.email = form.cleaned_data.get('email')
            user.save()

            # Save Phone & Role
            profile = user.profile
            profile.phone = form.cleaned_data.get('phone')
            profile.role = form.cleaned_data.get('role')
            profile.save()

            messages.success(
                request,
                "Registration successful! Please login."
            )

            return redirect('login')

        else:

            messages.error(
                request,
                "Please correct the errors below."
            )

    else:

        form = RegisterForm()


    return render(request, 'main/signup.html', {
        'form': form
    })


# ================= LOGIN =================
def login_view(request):

    if request.method == 'POST':

        form = LoginForm(request, data=request.POST)

        username = request.POST.get('username')
        password = request.POST.get('password')


        # Check if username exists
        if not User.objects.filter(username=username).exists():

            messages.error(
                request,
                "Username does not exist."
            )

            return render(request, 'main/login.html', {
                'form': form
            })


        # Authenticate
        user = authenticate(
            request,
            username=username,
            password=password
        )


        # Wrong password
        if user is None:

            messages.error(
                request,
                "Incorrect password."
            )

            return render(request, 'main/login.html', {
                'form': form
            })


        # ✅ LOGIN USER (IMPORTANT)
        login(request, user)


        # Admin redirect
        if user.is_superuser:

            messages.success(request, "Welcome Admin!")

            return redirect('admin_dashboard')


        # Role redirect
        role = user.profile.role


        messages.success(
            request,
            f"Welcome {username}! Login successful."
        )


        if role == 'seller':
            return redirect('seller_dashboard')

        else:
            return redirect('buyer_dashboard')


    else:

        form = LoginForm()


    return render(request, 'main/login.html', {
        'form': form
    })

def admin_only(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            messages.error(request, "Admin access only.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper

# ================= LOGOUT =================

def logout_view(request):

    logout(request)

    messages.info(
        request,
        "You have been logged out successfully."
    )

    return redirect('login')


# ================= DASHBOARD =================

@login_required(login_url='login')
def dashboard(request):

    properties = Property.objects.filter(owner=request.user)

    return render(request, 'main/dashboard.html', {
        'properties': properties
    })
# ================= BUYER DASHBOARD =================
from django.core.paginator import Paginator


from django.http import JsonResponse


@login_required(login_url='login')
def buyer_dashboard(request):

    limit = 6
    offset = int(request.GET.get('offset', 0))

    # properties = Property.objects.filter(approved=True)
    properties = Property.objects.filter(
                    approved=True
                ).select_related('owner')


    # Filters
    city = request.GET.get('city')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    property_type = request.GET.get('property_type')
    bedrooms = request.GET.get('bedrooms')
    bathrooms = request.GET.get('bathrooms')
    sort = request.GET.get('sort')


    if city:
        properties = properties.filter(city__icontains=city)

    if min_price:
        properties = properties.filter(price__gte=min_price)

    if max_price:
        properties = properties.filter(price__lte=max_price)

    if property_type:
        properties = properties.filter(property_type=property_type)

    if bedrooms:
        properties = properties.filter(bedrooms=bedrooms)

    if bathrooms:
        properties = properties.filter(bathrooms=bathrooms)


    if sort == 'price_low':
        properties = properties.order_by('price')

    elif sort == 'price_high':
        properties = properties.order_by('-price')

    elif sort == 'newest':
        properties = properties.order_by('-created_at')


    # Total before slicing  ✅ FIXED POSITION
    total = properties.count()

    # Slice only once
    paged_properties = properties[offset:offset+limit]


    # AJAX response
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        data = []

        for p in paged_properties:
            data.append({
                'id': p.id,
                'title': p.title,
                'price': str(p.price),
                'city': p.city,
                'image': p.image.url,
            })

        return JsonResponse({
            'data': data,
            'has_more': offset + limit < total
        })


    # First page load
    initial_properties = paged_properties

    return render(request, 'main/buyer_dashboard.html', {
        'properties': initial_properties,
        'initial_count': initial_properties.count(),
        'total': total,
    })


# =============== SELLER DASHBOARD =================

from .models import Inquiry

from django.http import JsonResponse


@login_required(login_url='login')
def seller_dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    limit = 6
    offset = int(request.GET.get('offset', 0))

    properties = Property.objects.filter(
        owner=request.user
    ).order_by('-created_at')

    total = properties.count()

    properties = properties[offset:offset+limit]


    # AJAX request (Load More)
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':

        data = []

        for p in properties:

            data.append({
                'id': p.id,
                'title': p.title,
                'price': str(p.price),
                'city': p.city,
                'image': p.image.url,
            })

        return JsonResponse({
            'data': data,
            'has_more': offset + limit < total
        })


    # First page load
    return render(request, 'main/seller_dashboard.html', {
        'properties': properties,
        'total': total,
    })



@login_required(login_url='login')
def add_property(request):

    # Allow admin also
    if not request.user.is_superuser and request.user.profile.role != 'seller':

        messages.error(
            request,
            "Only sellers or admin can add properties."
        )

        return redirect('buyer_dashboard')


    # Only Seller allowed
    if not request.user.is_superuser and request.user.profile.role != 'seller':

        messages.error(
            request,
            "Only sellers can add properties."
        )

        return redirect('buyer_dashboard')


    if request.method == 'POST':

        form = PropertyForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            prop = form.save(commit=False)

            prop.owner = request.user

            prop.save()

            messages.success(
                request,
                "Property submitted! Waiting for admin approval."
            )

            return redirect('seller_dashboard')

    else:

        form = PropertyForm()


    return render(request, 'main/add_property.html', {
        'form': form
    })
# ================= EDIT PROPERTY =================

@login_required(login_url='login')
def edit_property(request, pk):

    # Admin → any property
    if request.user.is_superuser:
        prop = get_object_or_404(Property, id=pk)

    # Seller → own only
    else:
        prop = get_object_or_404(
            Property,
            id=pk,
            owner=request.user
        )


    if request.method == 'POST':

        form = PropertyForm(
            request.POST,
            request.FILES,
            instance=prop
        )

        if form.is_valid():

            property_obj = form.save(commit=False)

            # Re-approval if seller edits
            if not request.user.is_superuser:
                property_obj.approved = False

            property_obj.save()

            messages.success(
                request,
                "Property updated successfully!"
            )

            if request.user.is_superuser:
                return redirect('admin_properties')
            else:
                return redirect('seller_dashboard')


    else:

        form = PropertyForm(instance=prop)


    return render(request, 'main/edit_property.html', {
        'form': form,
        'property': prop,
    })

@login_required(login_url='login')
def admin_dashboard(request):

    if not request.user.is_superuser:
        return redirect('home')

    properties = Property.objects.all().order_by('-created_at')

    return render(request, 'main/admin_dashboard.html', {
        'properties': properties
    })



# ================= DELETE PROPERTY =================

@login_required(login_url='login')
def delete_property(request, pk):

    # Admin → delete any
    if request.user.is_superuser:
        prop = get_object_or_404(Property, id=pk)

    # Seller → only own
    else:
        prop = get_object_or_404(
            Property,
            id=pk,
            owner=request.user
        )


    if request.method == 'POST':

        prop.delete()

        messages.success(
            request,
            "Property deleted successfully!"
        )

        if request.user.is_superuser:
            return redirect('admin_properties')
        else:
            return redirect('seller_dashboard')


    return render(request, 'main/delete_property.html', {
        'property': prop
    })



# ================= PROPERTY DETAILS =================
def property_detail(request, pk):

    try:
        # prop = Property.objects.get(id=pk, approved=True)
        prop = get_object_or_404(
                            Property,
                            id=pk,
                            approved=True
                        )

    except Property.DoesNotExist:

        messages.error(request, "This property is not available.")
        return redirect('home')

    return render(request, 'main/property_detail.html', {
        'property': prop
    })

# ================= SEND INQUIRY =================

@login_required(login_url='login')
def send_inquiry(request, pk):

    property_obj = get_object_or_404(Property, id=pk, approved=True)

    # Prevent seller sending to himself
    if property_obj.owner == request.user:
        messages.error(request, "You cannot inquire your own property.")
        return redirect('property_detail', pk=pk)

    # Prevent duplicate inquiry
    if Inquiry.objects.filter(
        buyer=request.user,
        property=property_obj
    ).exists():

        messages.warning(request, "You already sent inquiry.")
        return redirect('property_detail', pk=pk)


    if request.method == "POST":

        form = InquiryForm(request.POST)

        if form.is_valid():

            inquiry = form.save(commit=False)

            # User relations
            inquiry.buyer = request.user
            inquiry.seller = property_obj.owner
            inquiry.property = property_obj

            # Auto-fill buyer info (IMPORTANT)
            inquiry.name = request.user.username
            inquiry.email = request.user.email
            inquiry.phone = request.user.profile.phone

            # Save message
            inquiry.message = form.cleaned_data['message']

            inquiry.save()

            messages.success(request, "Inquiry sent successfully!")
            return redirect('buyer_dashboard')


    else:

        # Pre-fill form
        form = InquiryForm(initial={
            'name': request.user.username,
            'email': request.user.email,
            'phone': request.user.profile.phone,
        })


    return render(request, 'main/send_inquiry.html', {
        'form': form,
        'property': property_obj
    })

@login_required(login_url='login')
def view_inquiry(request, id):

    inquiry = get_object_or_404(
        Inquiry,
        id=id,
        seller=request.user
    )

    # Mark as read
    if inquiry.status == 'new':
        inquiry.status = 'read'
        inquiry.save()

    return render(request, 'main/view_inquiry.html', {
        'inquiry': inquiry
    })


@login_required(login_url='login')
def seller_inquiries(request):

    inquiries = Inquiry.objects.filter(
        seller=request.user
    ).select_related('buyer', 'property').order_by('-created_at')

    return render(request, 'main/seller_inquiries.html', {
        'inquiries': inquiries
    })
