from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from main.models import Property, Inquiry, Profile


# ================= ADMIN ONLY DECORATOR =================

def admin_only(view_func):

    def wrapper(request, *args, **kwargs):

        if not request.user.is_superuser:
            messages.error(request, "Admin access only.")
            return redirect('home')

        return view_func(request, *args, **kwargs)

    return wrapper


# ================= ADMIN DASHBOARD =================

@login_required
@admin_only
def admin_dashboard(request):

    # USERS
    total_users = User.objects.count()
    sellers = Profile.objects.filter(role='seller').count()
    buyers = Profile.objects.filter(role='buyer').count()

    # PROPERTIES
    total_properties = Property.objects.count()
    approved_properties = Property.objects.filter(approved=True).count()
    pending_properties = Property.objects.filter(approved=False).count()

    # INQUIRIES
    total_inquiries = Inquiry.objects.count()
    new_inquiries = Inquiry.objects.filter(status='new').count()
    read_inquiries = Inquiry.objects.filter(status='read').count()

    context = {

        'total_users': total_users,
        'sellers': sellers,
        'buyers': buyers,

        'total_properties': total_properties,
        'approved_properties': approved_properties,
        'pending_properties': pending_properties,

        'total_inquiries': total_inquiries,
        'new_inquiries': new_inquiries,
        'read_inquiries': read_inquiries,
    }

    return render(request, 'dashboard/admin_dashboard.html', context)


# ================= PROPERTY MANAGEMENT =================

@login_required
@admin_only
def admin_properties(request):

    properties = Property.objects.all().order_by('-created_at')

    return render(request, 'dashboard/admin_properties.html', {
        'properties': properties
    })

@login_required
@admin_only
def admin_users(request):

    users = User.objects.all().order_by('-date_joined')

    return render(request, 'dashboard/admin_users.html', {
        'users': users
    })

# ================= APPROVE PROPERTY =================

@login_required
@admin_only
def approve_property(request, id):

    prop = Property.objects.get(id=id)

    prop.approved = True
    prop.save()

    messages.success(request, "Property approved!")

    return redirect('admin_properties')


@login_required
@admin_only
def admin_inquiries(request):

    inquiries = Inquiry.objects.all().order_by('-created_at')

    return render(request, 'dashboard/admin_inquiries.html', {
        'inquiries': inquiries
    })
