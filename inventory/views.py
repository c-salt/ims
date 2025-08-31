from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.contrib import messages
from .models import EquipmentItem, Checkout, EquipmentType
from .forms import CustomUserCreationForm, RequestCheckoutForm


def is_staff(user):
    return user.is_staff


# --- Email Helper Functions ---
def send_request_notification_to_admin(checkout_request):
    subject = f"New Equipment Request: {checkout_request.equipment_item.name}"
    context = {'request': checkout_request}
    html_message = render_to_string('emails/request_submitted_admin.html', context)
    send_mail(subject, '', settings.DEFAULT_FROM_EMAIL, [settings.ADMIN_EMAIL], html_message=html_message)


def send_approval_email_to_user(checkout):
    subject = f"Your Checkout Request has been Approved"
    context = {'checkout': checkout}
    html_message = render_to_string('emails/request_approved_user.html', context)
    send_mail(subject, '', settings.DEFAULT_FROM_EMAIL, [checkout.user.email], html_message=html_message)


def send_denial_email_to_user(checkout_request):
    subject = f"Your Checkout Request has been Denied"
    context = {'request': checkout_request}
    html_message = render_to_string('emails/request_denied_user.html', context)
    send_mail(subject, '', settings.DEFAULT_FROM_EMAIL, [checkout_request.user.email], html_message=html_message)


# --- Standard Views ---
def home(request):
    return render(request, 'home.html')


def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})


# --- Authenticated User Views ---
@login_required
def dashboard(request):
    active_checkouts = Checkout.objects.filter(user=request.user, status='CHECKED_OUT',
                                               checkin_date__isnull=True).order_by('due_date')
    pending_requests = Checkout.objects.filter(user=request.user, status='REQUESTED').order_by('request_date')
    return render(request, 'dashboard.html',
                  {'active_checkouts': active_checkouts, 'pending_requests': pending_requests})


@login_required
def equipment_list(request):
    items = EquipmentItem.objects.all().order_by('name')
    types = EquipmentType.objects.all()
    return render(request, 'equipment_list.html', {'items': items, 'types': types})


@login_required
def equipment_detail(request, pk):
    item = get_object_or_404(EquipmentItem, pk=pk)
    active_checkout = Checkout.objects.filter(equipment_item=item, status='CHECKED_OUT',
                                              checkin_date__isnull=True).first()
    pending_request = Checkout.objects.filter(equipment_item=item, status='REQUESTED').first()
    history = Checkout.objects.filter(equipment_item=item).order_by('-request_date')
    return render(request, 'equipment_detail.html',
                  {'item': item, 'active_checkout': active_checkout, 'pending_request': pending_request,
                   'history': history})


@login_required
def request_checkout(request, pk):
    item = get_object_or_404(EquipmentItem, pk=pk, status='Available')
    if request.method == 'POST':
        form = RequestCheckoutForm(request.POST)
        if form.is_valid():
            checkout_request = form.save(commit=False)
            checkout_request.equipment_item = item
            checkout_request.user = request.user
            checkout_request.save()

            item.status = 'Reserved'
            item.save()

            send_request_notification_to_admin(checkout_request)
            messages.success(request, 'Your checkout request has been submitted for approval.')
            return redirect('dashboard')
    else:
        form = RequestCheckoutForm()
    return render(request, 'request_checkout_form.html', {'form': form, 'item': item})


# --- Staff-only Views ---
@user_passes_test(is_staff)
def request_list(request):
    requests = Checkout.objects.filter(status='REQUESTED').order_by('request_date')
    return render(request, 'request_list.html', {'requests': requests})


@user_passes_test(is_staff)
def approve_request(request, pk):
    checkout_request = get_object_or_404(Checkout, pk=pk, status='REQUESTED')
    item = checkout_request.equipment_item

    checkout_request.status = 'CHECKED_OUT'
    checkout_request.approved_by = request.user
    checkout_request.checkout_date = timezone.now()
    checkout_request.save()

    item.status = 'Checked Out'
    item.save()

    send_approval_email_to_user(checkout_request)
    messages.success(request, f"{item.name} has been checked out to {checkout_request.user.username}.")
    return redirect('request_list')


@user_passes_test(is_staff)
def deny_request(request, pk):
    checkout_request = get_object_or_404(Checkout, pk=pk, status='REQUESTED')
    item = checkout_request.equipment_item

    if request.method == 'POST':
        item.status = 'Available'
        item.save()

        send_denial_email_to_user(checkout_request)
        checkout_request.delete()

        messages.info(request, f"The request for {item.name} has been denied.")
        return redirect('request_list')

    return render(request, 'request_deny_confirm.html', {'request': checkout_request})


@user_passes_test(is_staff)
def checkin_item(request, pk):
    checkout = get_object_or_404(Checkout, pk=pk, status='CHECKED_OUT', checkin_date__isnull=True)
    item = checkout.equipment_item
    if request.method == 'POST':
        checkout.checkin_date = timezone.now()
        checkout.save()

        item.status = 'Available'
        item.save()
        messages.success(request, f"{item.name} has been checked in.")
        return redirect('equipment_detail', pk=item.pk)

    return render(request, 'checkin_confirm.html', {'checkout': checkout})


from django.shortcuts import render

# Create your views here.
