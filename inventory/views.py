from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib import messages
from .models import Product, Category
from .forms import CustomUserCreationForm


# ==========================
#  PRODUCT MANAGEMENT
# ==========================

@login_required
def product_list(request):
    query = request.GET.get('q')
    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()
    return render(request, 'product_list.html', {'products': products})


@login_required
def add_product(request):
    categories = Category.objects.all()  # Get all categories for dropdown

    if request.method == "POST":
        name = request.POST['name']
        category_id = request.POST['category']
        price = request.POST['price']
        quantity = request.POST['quantity']

        category = Category.objects.get(id=category_id)

        Product.objects.create(
            name=name,
            category=category,
            price=price,
            quantity=quantity
        )
        messages.success(request, "✅ Product added successfully!")
        return redirect('product_list')

    return render(request, 'add_product.html', {'categories': categories})


@login_required
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()

    if request.method == "POST":
        product.name = request.POST['name']
        category_id = request.POST['category']
        product.category = Category.objects.get(id=category_id)
        product.price = request.POST['price']
        product.quantity = request.POST['quantity']
        product.save()
        messages.success(request, "✅ Product updated successfully!")
        return redirect('product_list')

    return render(request, 'edit_product.html', {'product': product, 'categories': categories})


@login_required
def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    messages.warning(request, "🗑️ Product deleted successfully!")
    return redirect('product_list')


# ==========================
# 🏷️ CATEGORY MANAGEMENT
# ==========================

@login_required
def category_list(request):
    query = request.GET.get('q')
    if query:
        categories = Category.objects.filter(name__icontains=query)
    else:
        categories = Category.objects.all()
    return render(request, 'category_list.html', {'categories': categories})



@login_required
def add_category(request):
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")

        if name:  # basic validation
            Category.objects.create(name=name, description=description)
            return redirect('category_list')

    return render(request, 'add_category.html')

@login_required
def edit_category(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == "POST":
        category.name = request.POST['name']
        category.description = request.POST['description']
        category.save()
        messages.success(request, "✅ Category updated successfully!")
        return redirect('category_list')

    return render(request, 'edit_category.html', {'category': category})


@login_required
def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    messages.warning(request, "🗑️ Category deleted successfully!")
    return redirect('category_list')


# ==========================
# 📊 DASHBOARD
# ==========================

@login_required
def dashboard(request):
    total_products = Product.objects.count()
    total_categories = Category.objects.count()
    low_stock_products = Product.objects.filter(quantity__lt=5)
    low_stock_count = low_stock_products.count()

    return render(request, 'dashboard.html', {
        'total_products': total_products,
        'total_categories': total_categories,
        'low_stock_products': low_stock_products,
        'low_stock_count': low_stock_count,
    })



# ==========================
# 🔐 AUTHENTICATION
# ==========================

def custom_login(request):
    """Custom login view restricted to staff/superusers."""
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.is_staff or user.is_superuser:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, "Access denied — you are not authorized.")
        else:
            messages.error(request, "Invalid username or password.")
    return render(request, 'login.html')


def register(request):
    """User registration with custom form."""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "🎉 Account created successfully! Please log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'register.html', {'form': form})
