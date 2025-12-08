from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, F, ExpressionWrapper, FloatField
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.utils import timezone
from django.db import transaction
import calendar
import json

from .models import Product, Category, Purchase, Sale

# ============================
# ADMIN DECORATOR
# ============================
def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_superuser:
            return redirect("login")
        return view_func(request, *args, **kwargs)
    return wrapper

# ============================
# DASHBOARD
# ============================
@admin_required
def dashboard(request):
    total_products = Product.objects.count()
    total_categories = Category.objects.count()

    today = timezone.now().date()
    todays_sales = Sale.objects.filter(date=today).aggregate(total=Sum(F('quantity')*F('sale_price')))['total'] or 0
    todays_purchases = Purchase.objects.filter(date=today).aggregate(total=Sum(F('quantity')*F('purchase_price')))['total'] or 0

    # Last 6 months
    labels, sales_data, purchases_data = [], [], []
    for i in range(6):
        month = timezone.now().month - i
        year = timezone.now().year
        if month <= 0:
            month += 12
            year -= 1
        labels.append(calendar.month_name[month])
        month_sales = Sale.objects.filter(date__month=month, date__year=year).aggregate(total=Sum(F('quantity')*F('sale_price')))['total'] or 0
        month_purchases = Purchase.objects.filter(date__month=month, date__year=year).aggregate(total=Sum(F('quantity')*F('purchase_price')))['total'] or 0
        sales_data.append(month_sales)
        purchases_data.append(month_purchases)
    labels.reverse(); sales_data.reverse(); purchases_data.reverse()

    low_stock = Product.objects.filter(current_stock__lte=20)

    context = {
        "total_products": total_products,
        "total_categories": total_categories,
        "todays_sales": todays_sales,
        "todays_purchases": todays_purchases,
        "labels": json.dumps(labels),
        "sales_data": json.dumps([float(x) for x in sales_data]),
        "purchases_data": json.dumps([float(x) for x in purchases_data]),
        "low_stock": low_stock,
    }
    return render(request, "dashboard.html", context)

# ============================
# CATEGORY MANAGEMENT
# ============================
@admin_required
def category_list(request):
    return render(request, "category_list.html", {"categories": Category.objects.all()})

@admin_required
def category_add(request):
    if request.method == "POST":
        name = request.POST.get("name")
        desc = request.POST.get("description", "")
        if not name:
            messages.error(request, "Category name cannot be empty!")
            return redirect("add_category")
        Category.objects.create(name=name, description=desc)
        messages.success(request, "Category added successfully!")
        return redirect("category_list")
    return render(request, "add_category.html")

@admin_required
def category_edit(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == "POST":
        name = request.POST.get("name")
        desc = request.POST.get("description", "")
        if not name:
            messages.error(request, "Category name is required!")
            return redirect("edit_category", id=id)
        category.name = name
        category.description = desc
        category.save()
        messages.success(request, "Category updated successfully!")
        return redirect("category_list")
    return render(request, "edit_category.html", {"category": category})

@admin_required
def category_delete(request, id):
    get_object_or_404(Category, id=id).delete()
    messages.success(request, "Category deleted!")
    return redirect("category_list")

# ============================
# PRODUCT MANAGEMENT
# ============================
# ============================
# PRODUCT LIST VIEW
# ============================
@admin_required
def product_list(request):
    """
    Display all products with:
    - Name
    - Category
    - Current stock
    - Purchase price
    - Sale price
    """
    products = Product.objects.all()  # Get all products
    return render(request, "product_list.html", {"products": products})




# ============================
# ADD PRODUCT
# ============================
def add_product(request):
    categories = Category.objects.all()
    if request.method == "POST":
        name = request.POST.get("name")
        category_id = request.POST.get("category")
        purchase_price = float(request.POST.get("purchase_price", 0) or 0)
        sale_price = float(request.POST.get("sale_price", 0) or 0)
        quantity = int(request.POST.get("quantity", 0) or 0)

        try:
            category = Category.objects.get(id=category_id) if category_id else None
            Product.objects.create(
                name=name,
                category=category,
                current_stock=quantity,
                purchase_price=purchase_price,
                sale_price=sale_price
            )
            messages.success(request, "Product added successfully!")
            return redirect("product_list")
        except Exception as e:
            messages.error(request, f"Failed to add product: {e}")
            return redirect("add_product")
    return render(request, "add_product.html", {"categories": categories})

# ============================
# EDIT PRODUCT
# ============================
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)
    categories = Category.objects.all()
    if request.method == "POST":
        product.name = request.POST.get("name", product.name)
        category_id = request.POST.get("category")
        if category_id:
            product.category = Category.objects.get(id=category_id)
        product.current_stock = int(request.POST.get("quantity", product.current_stock or 0))
        product.purchase_price = float(request.POST.get("purchase_price", product.purchase_price or 0))
        product.sale_price = float(request.POST.get("sale_price", product.sale_price or 0))
        product.save()
        messages.success(request, "Product updated successfully!")
        return redirect("product_list")
    return render(request, "edit_product.html", {"product": product, "categories": categories})

@admin_required
def delete_product(request, id):
    get_object_or_404(Product, id=id).delete()
    messages.success(request, "Product deleted!")
    return redirect("product_list")

# ============================
# PURCHASE MANAGEMENT
# ============================


@admin_required
def purchase_list(request):
    # Annotate each purchase with total = quantity * purchase_price
    purchases = Purchase.objects.select_related("product").annotate(
        total=ExpressionWrapper(F("quantity") * F("purchase_price"), output_field=FloatField())
    ).order_by("-date")

    # Calculate total purchase value
    total_purchase_value = purchases.aggregate(
        total_sum=Sum("total")
    )["total_sum"] or 0

    return render(request, "purchase_list.html", {
        "purchases": purchases,
        "total_purchase_value": total_purchase_value,
    })


@admin_required
def add_purchase(request):
    products = Product.objects.all()
    if request.method == "POST":
        product = get_object_or_404(Product, id=request.POST.get("product"))
        qty = int(request.POST.get("quantity", 0) or 0)
        price = float(request.POST.get("purchase_price", 0) or 0)
        with transaction.atomic():
            Purchase.objects.create(product=product, quantity=qty, purchase_price=price)
            product.current_stock += qty
            product.save()
        messages.success(request, "Purchase added!")
        return redirect("purchase_list")
    return render(request, "add_purchase.html", {"products": products})

@admin_required
def edit_purchase(request, id):
    purchase = get_object_or_404(Purchase, id=id)
    products = Product.objects.all()
    old_qty = purchase.quantity or 0
    if request.method == "POST":
        new_product = get_object_or_404(Product, id=request.POST.get("product"))
        new_qty = int(request.POST.get("quantity", 0) or 0)
        price = float(request.POST.get("purchase_price", purchase.purchase_price or 0))
        with transaction.atomic():
            old_product = purchase.product
            old_product.current_stock -= old_qty
            old_product.save()
            new_product.current_stock += new_qty
            new_product.save()
            purchase.product = new_product
            purchase.quantity = new_qty
            purchase.purchase_price = price
            purchase.save()
        messages.success(request, "Purchase updated!")
        return redirect("purchase_list")
    return render(request, "edit_purchase.html", {"purchase": purchase, "products": products})

@admin_required
def delete_purchase(request, id):
    purchase = get_object_or_404(Purchase, id=id)
    with transaction.atomic():
        product = purchase.product
        product.current_stock -= purchase.quantity or 0
        product.save()
        purchase.delete()
    messages.success(request, "Purchase deleted!")
    return redirect("purchase_list")

# ============================
# SALES MANAGEMENT
# ============================
@admin_required
def sales_list(request):
    sales = Sale.objects.select_related("product").order_by("-date")
    return render(request, "sales_list.html", {"sales": sales})

@admin_required
def add_sale(request):
    products = Product.objects.all()
    if request.method == "POST":
        product = get_object_or_404(Product, id=request.POST.get("product"))
        qty = int(request.POST.get("quantity", 0) or 0)
        price = float(request.POST.get("sale_price", 0) or 0)
        if product.current_stock < qty:
            messages.error(request, "Not enough stock!")
            return redirect("add_sale")
        with transaction.atomic():
            Sale.objects.create(product=product, quantity=qty, sale_price=price)
            product.current_stock -= qty
            product.save()
        messages.success(request, "Sale added!")
        return redirect("sales_list")
    return render(request, "add_sale.html", {"products": products})

@admin_required
def edit_sales(request, id):
    sale = get_object_or_404(Sale, id=id)
    products = Product.objects.all()
    old_qty = sale.quantity or 0
    if request.method == "POST":
        new_product = get_object_or_404(Product, id=request.POST.get("product"))
        qty = int(request.POST.get("quantity", 0) or 0)
        price = float(request.POST.get("sale_price", sale.sale_price or 0))
        with transaction.atomic():
            old_prod = sale.product
            old_prod.current_stock += old_qty
            old_prod.save()
            if new_product.current_stock < qty:
                messages.error(request, "Not enough stock!")
                return redirect("sales_list")
            new_product.current_stock -= qty
            new_product.save()
            sale.product = new_product
            sale.quantity = qty
            sale.sale_price = price
            sale.save()
        messages.success(request, "Sale updated!")
        return redirect("sales_list")
    return render(request, "edit_sales.html", {"sale": sale, "products": products})

@admin_required
def delete_sale(request, id):
    sale = get_object_or_404(Sale, id=id)
    with transaction.atomic():
        product = sale.product
        product.current_stock += sale.quantity or 0
        product.save()
        sale.delete()
    messages.success(request, "Sale deleted!")
    return redirect("sales_list")

# ============================
# REPORTS
# ============================
from django.db.models import F, ExpressionWrapper, FloatField, Sum

@admin_required
def reports(request):
    # Annotate sales with total
    sales = Sale.objects.select_related("product").annotate(
        total=ExpressionWrapper(F("quantity") * F("sale_price"), output_field=FloatField())
    ).order_by("-date")

    # Annotate purchases with total
    purchases = Purchase.objects.select_related("product").annotate(
        total=ExpressionWrapper(F("quantity") * F("purchase_price"), output_field=FloatField())
    ).order_by("-date")

    # Summary totals
    total_sales_amount = sales.aggregate(total=Sum("total"))["total"] or 0
    total_purchase_amount = purchases.aggregate(total=Sum("total"))["total"] or 0
    profit = total_sales_amount - total_purchase_amount

    return render(request, "reports.html", {
        "sales": sales,
        "purchases": purchases,
        "total_sales_amount": total_sales_amount,
        "total_purchase_amount": total_purchase_amount,
        "profit": profit,
    })


# ============================
# LOGIN / LOGOUT
# ============================
def custom_login(request):
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username"), password=request.POST.get("password"))
        if user and user.is_superuser:
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Invalid admin credentials!")
    return render(request, "login.html")

def custom_logout(request):
    logout(request)
    return redirect("login")
















