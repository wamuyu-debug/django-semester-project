
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import RegistrationForm
from django.shortcuts import get_object_or_404
from .models import Product
from .forms import ProductForm


def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('product_list')

    else:
        form = RegistrationForm()

    return render(request, 'products/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('product_list')

    else:
        form = AuthenticationForm()

    return render(request, 'products/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return redirect('product_list')


@login_required
def product_list(request):
    products = Product.objects.filter(created_by=request.user)

    # Product search
    search_query = request.GET.get('search', '')

    if search_query:
        products = products.filter(name__icontains=search_query)

    # Dashboard statistics
    all_products = Product.objects.filter(created_by=request.user)

    total_products = all_products.count()
    available_products = all_products.filter(quantity__gt=5).count()
    low_stock = all_products.filter(
        quantity__gt=0,
        quantity__lte=5
    ).count()
    out_of_stock = all_products.filter(quantity=0).count()

    return render(request, 'products/product_list.html', {
        'products': products,
        'search_query': search_query,
        'total_products': total_products,
        'available_products': available_products,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
    })


@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            return redirect('product_list')

    else:
        form = ProductForm()

    return render(request, 'products/add_product.html', {
        'form': form
    })


@login_required
def edit_product(request, product_id):
    product = get_object_or_404(
        Product, id=product_id, created_by=request.user
    )

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)

        if form.is_valid():
            form.save()
            return redirect('product_list')

    else:
        form = ProductForm(instance=product)

    return render(request, 'products/edit_product.html', {
        'form': form
    })


@login_required
def delete_product(request, product_id):
    product = get_object_or_404(
        Product, id=product_id, created_by=request.user
    )

    if request.method == 'POST':
        product.delete()
        return redirect('product_list')

    return render(request, 'products/delete_product.html', {
        'product': product
    })
