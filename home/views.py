from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect

from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)

from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth.password_validation import validate_password
from django.contrib import messages

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.views.decorators.http import require_POST

from functools import wraps
from datetime import date

from .models import (
    Contact,
    City,
    Status,
    Customer,
    Service,
    Service_Man,
    Booking,
    BookUpdate,
)


def admin_required(view_func):

    @wraps(view_func)
    @login_required(login_url='admin_login')
    def wrapper(request, *args, **kwargs):

        if not request.user.is_superuser:
            messages.error(
                request,
                'You are not authorized to access this page.'
            )
            return redirect('error')

        return view_func(request, *args, **kwargs)

    return wrapper

# Create your views here.
def index(request):
    services = Service.objects.all()
    return render(request, 'index.html', {'services': services})


def error(request):
    return render(request, 'error.html', status=403)



def notification(request=None):

    # Restrict direct page access to administrators

    if request is not None:

        if not request.user.is_authenticated:
            return redirect('admin_login')

        if not request.user.is_superuser:
            return redirect('error')

    # Retrieve pending provider registrations

    new = Service_Man.objects.filter(
        status__status='pending'
    ).select_related(
        'user',
        'service',
        'city',
        'status'
    ).order_by(
        '-date_joined',
        '-id'
    )

    context = {
        'count': new.count(),
        'new': new,
    }

    # Internal usage by dashboard()

    if request is None:
        return context

    # Dedicated notification page

    return render(
        request,
        'notification.html',
        context
    )



def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':

        name = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        content = request.POST['content']

        if name != "" and email != "" and phone != "" and content != "":
            mycontact = Contact(name=name, email=email,
                                phone=phone, content=content)
            mycontact.save()
            messages.success(
                request, 'Thank You For submitting form. We will reach you ASAP!!')

        else:
            messages.error(request, 'Please Fill Up the Form Correctly!!')

    return render(request, 'contact.html')


def handleLogin(request):

    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':

        username = request.POST.get(
            'loginusername', ''
        ).strip().lower()

        password = request.POST.get('loginpass', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:
            messages.error(
                request,
                'Invalid username or password.'
            )
            return redirect('login')

        is_customer = Customer.objects.filter(
            user=user
        ).exists()

        is_provider = Service_Man.objects.filter(
            user=user,
            status__status='Accept'
        ).exists()

        if is_customer or is_provider:

            login(request, user)

            messages.success(
                request,
                'You have successfully logged in.'
            )

            return redirect('index')

        messages.error(
            request,
            'Your account is pending approval or is not authorized.'
        )

        return redirect('login')

    return render(
        request,
        'login_register.html',
        {'page': 'login'}
    )

def admin_login(request):

    if request.user.is_authenticated:

        if request.user.is_superuser:
            return redirect('dashboard')

        return redirect('error')

    if request.method == 'POST':

        username = request.POST.get(
            'logusername', ''
        ).strip().lower()

        password = request.POST.get('logpass', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is None:

            messages.error(
                request,
                'Invalid administrator credentials.'
            )

            return redirect('admin_login')

        if not user.is_superuser:

            messages.error(
                request,
                'Administrator access is required.'
            )

            return redirect('admin_login')

        login(request, user)

        messages.success(
            request,
            'Welcome to GharSewa Administration.'
        )

        return redirect('dashboard')

    return render(
        request,
        'login_register.html',
        {'page': 'admin_login'}
    )       


@admin_required
def admin_register(request):

    if request.method == 'POST':

        username = request.POST.get(
            'admin_username', ''
        ).strip().lower()

        email = request.POST.get(
            'admin_email', ''
        ).strip()

        password1 = request.POST.get('pw1', '')
        password2 = request.POST.get('pw2', '')

        fname = request.POST.get('a_fname', '').strip()
        lname = request.POST.get('a_lname', '').strip()

        if not username or not email:

            messages.error(
                request,
                'Username and email are required.'
            )

        elif User.objects.filter(
            username__iexact=username
        ).exists():

            messages.error(request, 'Username already exists.')

        elif User.objects.filter(
            email__iexact=email
        ).exists():

            messages.error(request, 'Email already exists.')

        elif password1 != password2:

            messages.error(request, 'Passwords do not match.')

        else:

            try:

                validate_email(email)

                candidate = User(
                    username=username,
                    email=email,
                    first_name=fname,
                    last_name=lname
                )

                validate_password(password1, candidate)

                User.objects.create_superuser(
                    username=username,
                    email=email,
                    password=password1,
                    first_name=fname,
                    last_name=lname
                )

                messages.success(
                    request,
                    'Administrator account created successfully.'
                )

                return redirect('dashboard')

            except ValidationError as exc:

                for message in exc.messages:
                    messages.error(request, message)

            except IntegrityError:

                messages.error(
                    request,
                    'The administrator account could not be created.'
                )

    return render(
        request,
        'login_register.html',
        {'page': 'admin'}
    )

def user_register(request):

    if request.user.is_authenticated:
        return redirect('index')

    services = Service.objects.all()
    cities = City.objects.all()

    if request.method == 'POST':

        data = request.POST

        username = data.get(
            'user_username', ''
        ).strip().lower()

        email = data.get('user_email', '').strip()
        fname = data.get('user_fname', '').strip()
        lname = data.get('user_lname', '').strip()

        password1 = data.get('user_pass1', '')
        password2 = data.get('user_pass2', '')

        try:

            validate_registration(
                username,
                email,
                password1,
                password2,
                fname,
                lname
            )

            service = Service.objects.filter(
                pk=int(data.get('service', ''))
            ).first()

            city = City.objects.filter(
                pk=int(data.get('city', ''))
            ).first()

            experience = int(data.get('exp') or 0)

            if not service or not city:
                raise ValidationError(
                    'Select a valid service and work location.'
                )

            if experience < 0:
                raise ValidationError(
                    'Experience cannot be negative.'
                )

            status = Status.objects.filter(
                status='pending'
            ).first()

            if status is None:
                raise ValidationError(
                    'Registration is temporarily unavailable.'
                )

            with transaction.atomic():

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1,
                    first_name=fname,
                    last_name=lname
                )

                Service_Man.objects.create(
                    user=user,
                    image=request.FILES.get('image'),
                    cert=request.FILES.get('cert'),
                    phone=data.get('user_phone', ''),
                    address=data.get('user_address', ''),
                    service=service,
                    city=city,
                    experience=experience,
                    status=status
                )

            messages.success(
                request,
                'Registration successful. Your account is pending approval.'
            )

            return redirect('login')

        except ValidationError as exc:

            for message in exc.messages:
                messages.error(request, message)

        except (ValueError, TypeError):

            messages.error(
                request,
                'Please enter valid professional information.'
            )

        except IntegrityError:

            messages.error(
                request,
                'Unable to create your account.'
            )

    context = {
        'page': 'user_register',
        'services': services,
        'city': cities,
    }

    return render(request, 'login_register.html', context)

def customer_register(request):

    if request.user.is_authenticated:
        return redirect('index')

    if request.method == 'POST':

        data = request.POST

        username = data.get(
            'customer_username', ''
        ).strip().lower()

        email = data.get('customer_email', '').strip()
        fname = data.get('customer_fname', '').strip()
        lname = data.get('customer_lname', '').strip()

        password1 = data.get('customer_pass1', '')
        password2 = data.get('customer_pass2', '')

        try:

            validate_registration(
                username,
                email,
                password1,
                password2,
                fname,
                lname
            )

            with transaction.atomic():

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1,
                    first_name=fname,
                    last_name=lname
                )

                Customer.objects.create(
                    user=user,
                    image=request.FILES.get('c_image'),
                    phone=data.get('customer_phone', ''),
                    address=data.get('customer_address', '')
                )

            messages.success(
                request,
                'Account created successfully. Please log in.'
            )

            return redirect('login')

        except ValidationError as exc:

            for message in exc.messages:
                messages.error(request, message)

        except IntegrityError:

            messages.error(
                request,
                'Unable to create your account.'
            )

    return render(
        request,
        'login_register.html',
        {'page': 'customer_register'}
    )

def validate_registration(
    username,
    email,
    password1,
    password2,
    first_name,
    last_name
):

    if not all([
        username,
        email,
        password1,
        first_name,
        last_name
    ]):
        raise ValidationError(
            'Please complete all required account information.'
        )

    if User.objects.filter(
        username__iexact=username
    ).exists():
        raise ValidationError('Username already exists.')

    if User.objects.filter(
        email__iexact=email
    ).exists():
        raise ValidationError('Email already exists.')

    if password1 != password2:
        raise ValidationError('Passwords do not match.')

    validate_email(email)

    candidate = User(
        username=username,
        email=email,
        first_name=first_name,
        last_name=last_name
    )

    validate_password(password1, candidate)


@login_required(login_url='login')
def handleLogout(request):
    logout(request)
    messages.success(request, 'User logout successfully!')
    return redirect('index')


def services(request):
    services = Service.objects.all()
    return render(request, 'services.html', {'services': services})

def serviceView(request, myid):

    service = get_object_or_404(Service, pk=myid)

    users = Service_Man.objects.filter(
        service=service,
        status__status='Accept'
    ).select_related(
        'user',
        'city',
        'service',
        'status'
    )

    context = {
        'service': service,
        'users': users,
    }

    return render(
        request,
        'service_view.html',
        context
    )


@login_required(login_url='login')
def addService(request):
    if not request.user.is_staff:
        return redirect('error')

    if request.method == 'POST':
        data = request.POST
        image = request.FILES.get('image')

        if Service.objects.filter(service_name=data['service_name']).exists():
            print('Service Already Exists.')

        else:
            service = Service.objects.create(
                service_name=data['service_name'],
                service_desc=data['service_desc'],
                image=image
            )
            messages.success(request, 'Service Added!!')
            return redirect('allservices')

    return render(request, 'add_service.html')


@login_required(login_url='login')
def profile(request):

    if request.user.is_superuser:
        return redirect('admin_profile')

    customer = Customer.objects.filter(
        user=request.user
    ).first()

    if customer:

        return render(
            request,
            'profile.html',
            {
                'profile': customer,
                'page': False,
            }
        )

    provider = Service_Man.objects.select_related(
        'user',
        'service',
        'city',
        'status'
    ).filter(user=request.user).first()

    if provider:

        return render(
            request,
            'profile.html',
            {
                'profile': provider,
                'page': True,
            }
        )

    messages.error(request, 'Profile not found.')

    return redirect('error')


# @login_required(login_url='login')
@admin_required
def dashboard(request):

    notifications = notification()

    services = Service.objects.count()
    customers = Customer.objects.count()
    providers = Service_Man.objects.count()

    context = {
        'count': notifications['count'],
        'new': notifications['new'],

        'services': services,
        'customers': customers,
        'users': providers,

        # Legacy template compatibility
        'customer': customers,
        'service_man': providers,
        'service': services,
    }

    return render(
        request,
        'admin/dashboard.html',
        context
    )


@admin_required
def allServices(request):

    services = Service.objects.all().order_by(
        'service_name'
    )

    return render(
        request,
        'admin/allservices.html',
        {'services': services}
    )


@admin_required
def allUsers(request):

    users = Service_Man.objects.select_related(
        'user',
        'service',
        'city',
        'status'
    ).order_by('-status')

    return render(
        request,
        'admin/allusers.html',
        {'users': users}
    )


@admin_required
def allCustomers(request):

    customers = Customer.objects.select_related(
        'user'
    ).order_by('-date_joined')

    return render(
        request,
        'admin/allcustomers.html',
        {'customers': customers}
    )


@login_required(login_url='login')
def editServices(request, pid):
    if not request.user.is_staff:
        return redirect('error')

    ser = Service.objects.get(service_id=pid)

    if request.method == 'POST':
        data = request.POST
        try:
            image = request.FILES['image']
            ser.image = image
            ser.save()
        except:
            pass

        ser.service_name = data['service_name']
        ser.service_desc = data['service_desc']
        ser.save()

        messages.success(request, 'Service Updated!!')

    return render(request, 'admin/edit_services.html', {'ser': ser})


@admin_required
@require_POST
def deleteService(request, myid):

    service = get_object_or_404(Service, pk=myid)
    service.delete()

    messages.success(request, 'Service deleted.')

    return redirect('allservices')




@admin_required
@require_POST
def deleteUser(request, myid):

    provider = get_object_or_404(Service_Man, pk=myid)

    with transaction.atomic():

        if provider.user and not provider.user.is_staff:
            provider.user.delete()
        else:
            provider.delete()

    messages.success(request, 'Service provider deleted.')

    return redirect('allusers')



@admin_required
@require_POST
def acceptUser(request, myid):

    status = get_object_or_404(
        Status,
        status='Accept'
    )

    updated = Service_Man.objects.filter(
        pk=myid,
        status__status='pending'
    ).update(status=status)

    if updated:

        messages.success(
            request,
            'Service provider approved successfully.'
        )

    else:

        messages.warning(
            request,
            'This application is no longer pending.'
        )

    if request.POST.get('source') == 'notification':
        return redirect('notification')

    return redirect('allusers')

    




@admin_required
@require_POST
def deleteCustomer(request, myid):

    customer = get_object_or_404(Customer, pk=myid)

    with transaction.atomic():

        if customer.user and not customer.user.is_staff:
            customer.user.delete()
        else:
            customer.delete()

    messages.success(request, 'Customer deleted.')

    return redirect('allcustomers')


@admin_required
def feedback(request):

    msg = Contact.objects.all().order_by('-timeStamp')

    return render(
        request,
        'admin/feedback.html',
        {'msg': msg}
    )

@admin_required
@require_POST
def deleteFeedback(request, myid):

    feedback_item = get_object_or_404(Contact, pk=myid)
    feedback_item.delete()

    messages.success(request, 'Feedback deleted.')

    return redirect('feedback')


@admin_required
def adminProfile(request):

    return render(
        request,
        'admin/admin_profile.html',
        {'profile': request.user}
    )


@login_required(login_url='login')
def editAdmin(request, pid):
    if not request.user.is_staff:
        return redirect('error')

    user = User.objects.get(username=request.user)
    edit = 'profile'
    if request.method == 'POST':
        username = request.POST['admin_username']
        email = request.POST['admin_email']
        fname = request.POST['a_fname']
        lname = request.POST['a_lname']

        user.username = username
        user.email = email
        user.first_name = fname
        user.last_name = lname
        # print(user.username, user.email, user.first_name, user.last_name)
        user.save()
        messages.info(request, 'Profile Updated!')
        return redirect('admin_profile')

    return render(request, 'admin/edit_admin.html', {'user': user, 'edit': edit})


@login_required(login_url='login')
def changeAdminpass(request, pid):
    if not request.user.is_staff:
        return redirect('error')

    user = User.objects.get(username=request.user)
    edit = 'pass'
    if request.method == 'POST':
        old_password = request.POST['pw']
        new_password = request.POST['pw1']
        again_password = request.POST['pw2']

        if user.check_password(old_password) == True:  # Check the old password
            if new_password == again_password:
                user.set_password(new_password)  # Change the new password
                user.save()
                messages.success(
                    request, 'Password changed successfully! Please Login Again!!')
                return redirect('index')
        else:
            messages.error(request, "Password donot match!!")
            return HttpResponseRedirect("")

    return render(request, 'admin/edit_admin.html', {'user': user, 'edit': edit})


# Edit Profile
@login_required(login_url='login')
def edit_profile(request):

    u = request.user

    if u.is_superuser:
        return redirect('admin_profile')

    user = Customer.objects.filter(user=u).first()
    page = False

    if user is None:

        user = Service_Man.objects.filter(user=u).first()
        page = True

    if user is None:
        return redirect('error')

    context = {
        'page': page,
        'services': Service.objects.all(),
        'city': City.objects.all(),
        'user': user,
    }

    if request.method == 'POST':

        data = request.POST

        username = data.get(
            'username', ''
        ).strip().lower()

        email = data.get('email', '').strip()

        try:

            if not username:
                raise ValidationError('Username is required.')

            validate_email(email)

            if User.objects.exclude(pk=u.pk).filter(
                username__iexact=username
            ).exists():

                raise ValidationError(
                    'Username already exists.'
                )

            if User.objects.exclude(pk=u.pk).filter(
                email__iexact=email
            ).exists():

                raise ValidationError(
                    'Email already exists.'
                )

            with transaction.atomic():

                u.username = username
                u.email = email
                u.first_name = data.get('fname', '').strip()
                u.last_name = data.get('lname', '').strip()

                user.phone = data.get('phone', '')
                user.address = data.get('address', '')

                image = request.FILES.get('image')

                if image:
                    user.image = image

                if page:

                    experience = int(data.get('exp') or 0)

                    if experience < 0:

                        raise ValidationError(
                            'Experience cannot be negative.'
                        )

                    user.experience = experience

                    user.service = get_object_or_404(
                        Service,
                        pk=int(data.get('service', ''))
                    )

                    user.city = get_object_or_404(
                        City,
                        pk=int(data.get('city', ''))
                    )

                    certificate = request.FILES.get('cert')

                    if certificate:
                        user.cert = certificate

                u.save()
                user.save()

            messages.success(
                request,
                'Profile updated successfully.'
            )

            return redirect('profile')

        except ValidationError as exc:

            for message in exc.messages:
                messages.error(request, message)

        except (ValueError, TypeError, IntegrityError):

            messages.error(
                request,
                'Unable to update profile. Check your information.'
            )

    return render(request, 'editprofile.html', context)


# Customer Booking
@login_required(login_url='login')
def customerBooking(request, pid):

    customer = Customer.objects.filter(
        user=request.user
    ).first()

    if customer is None:

        messages.error(
            request,
            'Only customers can book services.'
        )

        return redirect('services')

    serv = get_object_or_404(
        Service_Man.objects.select_related(
            'user',
            'service',
            'city'
        ),
        user_id=pid,
        status__status='Accept'
    )

    if request.method == 'POST':

        try:

            booking_date = date.fromisoformat(
                request.POST.get('date', '')
            )

            booking_days = request.POST.get('day', '').strip()
            booking_hours = request.POST.get('hour', '').strip()

            if booking_date < date.today():

                raise ValidationError(
                    'Booking date cannot be in the past.'
                )

            if not booking_days or not booking_hours:

                raise ValidationError(
                    'Please complete the booking information.'
                )

            status = get_object_or_404(
                Status,
                status='pending'
            )

            Booking.objects.create(
                status=status,
                user=serv,
                customer=customer,
                book_date=booking_date,
                book_days=booking_days,
                book_hours=booking_hours
            )

            messages.success(
                request,
                'Your booking request has been submitted.'
            )

            return redirect('booking_details')

        except ValueError:

            messages.error(
                request,
                'Please select a valid booking date.'
            )

        except ValidationError as exc:

            for message in exc.messages:
                messages.error(request, message)

    return render(
        request,
        'booking.html',
        {
            'serv': serv,
            'customer': customer,
        }
    )

# Customer Booking Details
@login_required(login_url='login')
def bookingDetails(request):

    customer = Customer.objects.filter(
        user=request.user
    ).first()

    if customer is None:

        if Service_Man.objects.filter(
            user=request.user
        ).exists():

            return redirect('user_booking')

        return redirect('error')

    books = Booking.objects.filter(
        customer=customer
    ).select_related(
        'customer__user',
        'user__user',
        'user__service',
        'status'
    ).order_by('-book_date')

    return render(
        request,
        'booking_details.html',
        {
            'books': books,
            'page': True,
        }
    )




# Customer Cancellation View

@login_required(login_url='login')
@require_POST
def cancelBooking(request, pid):

    deleted, _ = Booking.objects.filter(
        pk=pid,
        customer__user=request.user
    ).exclude(
        status__status='Accept'
    ).delete()

    if not deleted:
        messages.error(
            request,
            'This booking cannot be cancelled.'
        )
    else:
        messages.success(
            request,
            'Booking cancelled successfully.'
        )

    return redirect('booking_details')




@login_required(login_url='login')
@require_POST
def spcancelBooking(request, pid):

    status = get_object_or_404(
        Status,
        status='Reject'
    )

    updated = Booking.objects.filter(
        pk=pid,
        user__user=request.user,
        status__status='pending'
    ).update(status=status)

    if updated:
        messages.success(request, 'Booking rejected.')
    else:
        messages.error(
            request,
            'This booking cannot be rejected.'
        )

    return redirect('user_booking')



# Service Provider Details
@login_required(login_url='login')
def bookingStatus(request, pid):

    books = Booking.objects.select_related(
        'customer__user',
        'user__user',
        'user__service',
        'status'
    )

    if not request.user.is_superuser:

        books = books.filter(
            Q(customer__user=request.user)
            |
            Q(user__user=request.user)
        )

    book = get_object_or_404(books, pk=pid)

    return render(
        request,
        'booking_status.html',
        {'book': book}
    )


# Service Provider Booking Details
@login_required(login_url='login')
def userBooking(request):

    provider = Service_Man.objects.filter(
        user=request.user
    ).first()

    if provider is None:
        return redirect('error')

    books = Booking.objects.filter(
        user=provider
    ).select_related(
        'customer__user',
        'user__user',
        'user__service',
        'status'
    ).order_by('-book_date')

    return render(
        request,
        'booking_details.html',
        {
            'books': books,
            'page': False,
        }
    )
# Booking Confirm View


@login_required(login_url='login')
@require_POST
def accept_confirmation(request, pid):

    status = get_object_or_404(
        Status,
        status='Accept'
    )

    updated = Booking.objects.filter(
        pk=pid,
        user__user=request.user,
        status__status='pending'
    ).update(status=status)

    if updated:
        messages.success(
            request,
            'Booking confirmed successfully.'
        )
    else:
        messages.error(
            request,
            'This booking cannot be confirmed.'
        )

    return redirect('user_booking')


@admin_required
def adminBooking(request):

    books = Booking.objects.select_related(
        'customer__user',
        'user__user',
        'user__service',
        'status'
    ).order_by('-book_date')

    return render(
        request,
        'admin/admin_booking.html',
        {'books': books}
    )


@login_required(login_url='login')
def adminCity(request):
    if not request.user.is_staff:
        return redirect('error')

    cities = City.objects.all()

    if request.method == 'POST':
        city = request.POST['city']

        if City.objects.filter(city=city).exists():
            messages.error(request, f'{city} already exists')
            return redirect('city_list')

        else:
            City.objects.create(city=city)
            messages.success(request, f'{city} Added successfully')
            return redirect('city_list')

    return render(request, 'admin/city_list.html', {'cities': cities})


@admin_required
@require_POST
def deleteCity(request, pid):

    city = get_object_or_404(City, pk=pid)
    city_name = city.city

    city.delete()

    messages.success(
        request,
        f'{city_name} deleted successfully.'
    )

    return redirect('city_list')


def search(request):

    query = request.GET.get('search', '').strip()

    if not query or len(query) > 78:

        service = Service.objects.none()

    else:

        service = Service.objects.filter(
            Q(service_name__icontains=query)
            |
            Q(service_desc__icontains=query)
        ).order_by('service_name')

    context = {
        'service': service,
        'query': query,
        'page': True,
    }

    return render(request, 'search.html', context)


def searchProvider(request):

    context = {
        'page': False,
        'city': City.objects.all(),
        'service': Service.objects.all(),
    }

    if request.method == 'POST':

        try:

            city_id = int(request.POST.get('city', ''))
            service_id = int(request.POST.get('service', ''))

        except (ValueError, TypeError):

            messages.error(
                request,
                'Please select a service and location.'
            )

            return render(
                request,
                'search_sp.html',
                context
            )

        city = get_object_or_404(City, pk=city_id)

        service = get_object_or_404(
            Service,
            pk=service_id
        )

        users = Service_Man.objects.filter(
            city=city,
            service=service,
            status__status='Accept'
        ).select_related(
            'user',
            'city',
            'service',
            'status'
        )

        return render(
            request,
            'search.html',
            {
                'ct': city,
                'serv': service,
                'users': users,
                'page': False,
            }
        )

    return render(request, 'search_sp.html', context)

@login_required(login_url='login')
def user_profile(request):
    if request.user.is_staff:

        category = request.GET.get('category')

        if category == None:
            services = Service.objects.all()
            count = services.count()
            category = 'Total Services Offered'

            return render(request, 'user_profile.html', {'services': services, 'count': count, 'category': category},)

        elif category == 'users':
            users = Service_Man.objects.all()
            count = users.count()
            category = 'Total Service-Man'

            return render(request, 'user_profile.html', {'users': users, 'count': count, 'category': category})

        elif category == 'customer':
            customers = Customer.objects.all()
            count = customers.count()

            category = "Total Customers"
            return render(request, 'user_profile.html', {'customers': customers, 'count': count, 'category': category})

        else:

            return render(request, 'user_profile.html')

    else:
        return HttpResponse('Error')


@admin_required
def admin_home(request):

    services = Service.objects.all()

    users = Service_Man.objects.select_related(
        'user',
        'service',
        'city',
        'status'
    )

    customers = Customer.objects.select_related('user')

    context = {
        'services': services,
        'users': users,
        'customers': customers,

        'total_services': services.count(),
        'total_users': users.count(),
        'total_customers': customers.count(),
    }

    return render(request, 'admin_home.html', context)