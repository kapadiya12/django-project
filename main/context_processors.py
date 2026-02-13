from .models import Inquiry

def inquiry_count(request):

    if request.user.is_authenticated:

        if hasattr(request.user, 'profile') and request.user.profile.role == 'seller':

            count = Inquiry.objects.filter(
                seller=request.user,
                status='new'
            ).count()

            return {'inquiry_count': count}

    return {'inquiry_count': 0}
