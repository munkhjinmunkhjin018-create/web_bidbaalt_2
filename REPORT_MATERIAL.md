# Olive & June — Бие даалт №2-ын тайлангийн материал

**Шалгасан огноо** 2026-12-11  
**Тулгасан эх** Git-ийн `4ada878` дахь анхны Django хувилбар, `0202512` дахь Бие даалт №1-ийн хамгийн сүүлийн commit, одоогийн ажлын хавтас. Өмнөх Figma эх, тайлан тусад нь байгаагүй тул дизайны харьцуулалтыг Git-д хадгалагдсан HTML, CSS, зургаар хийв. SQLite-ээс зөвхөн хүснэгтийн тоо болон нийтэд харагдах бүтээгдэхүүний өгөгдлийг уншив.

## 1. Төслийн ерөнхий мэдээлэл

Olive & June сэдэвтэй дэлгүүрийн эхний статик HTML загварыг SQLite-тай динамик Django сайтад шилжүүлсэн. Хэрэглэгч бараа үзэх, хайх, хадгалах, сагслах, бүртгүүлэх, нэвтрэх, туршилтын захиалга өгөх боломжтой. Ажилтан барааны каталог, үлдэгдэл, захиалгын төлөвийг удирдана. Барааны дэлгэрэнгүй нь текстийн төстэй байдлаар тооцсон AI зөвлөмжтэй.

| Технологи | Хувилбар, зориулалт |
|---|---|
| Python | Шалгалтын орчин `3.13.7`. `pyproject.toml`-д `>=3.12`. |
| Django | `6.1.2`. URL, ORM, template, auth, form, admin, test. |
| SQLite | Ашиглаж буй runtime `3.50.4`. Локал өгөгдлийн сан `db.sqlite3`. |
| HTML, CSS, JavaScript | Django template, Flexbox, Grid, Fetch API, HTML dialog. Frontend ажиллуулахад тусдаа build хэрэгсэл шаардахгүй. |
| scikit-learn | `1.10.0`. TF-IDF ба cosine similarity. Тооцооны гол хамаарал NumPy `2.5.5`, SciPy `1.18.1`. |
| Pillow | `13.0.0`. `ImageField`-ийн зураг шалгах болон зураг байршуулах тест. |
| python-dotenv | `1.2.4`. Локал `.env`-г уншина. |
| WhiteNoise | `6.12.0`. Static файлын шахсан, hash бүхий manifest storage. |
| Бусад pinned сан | `asgiref 3.13.0`, `cloudpickle 3.1.3`, `joblib 1.6.0`, `narwhals 2.31.0`, `sqlparse 0.6.1`, `threadpoolctl 3.8.0`, `tzdata 2026.6`. Хувилбарыг `requirements.txt`-д тогтоосон. |

```text
bid_baalt/
├── manage.py
├── config/                         # settings, төслийн URL, ASGI, WSGI
├── pages/
│   ├── apps.py, urls.py, views.py
│   ├── static/pages/               # style.css, dynamic.css, search.js, bag.js, images/, logo/
│   └── templates/                  # 404.html болон pages/ доторх хуудсууд
├── shop/
│   ├── apps.py, models.py, admin.py, forms.py, urls.py, views.py
│   ├── cart.py, wishlist.py, recommendations.py, context_processors.py
│   ├── tests.py
│   ├── fixtures/catalog.json
│   ├── migrations/                 # 0001–0005
│   └── templates/shop/             # бараа, сагс, checkout, CRUD
├── docs/                          # өмнөх Word тайлан, draw.io эх
├── .env.example, .gitignore, requirements.txt, pyproject.toml
├── .env, db.sqlite3, venv/         # локал, Git-д үл орно
├── staticfiles/                    # collectstatic-аар үүсдэг
└── REPORT_MATERIAL.md
```

- **`config`** нь төслийн тохиргоо, admin ба хоёр app-ийн URL холболт, серверийн WSGI/ASGI эхлэх цэгийг хариуцна. `pyproject.toml`-д Vercel-ийн `config.asgi:application` тохиргоо бий. Нийтийн deployment-ийг энэ шалгалтаар туршаагүй.
- **`pages`** нь нүүр, дэлгүүрийн URL, Best Seller, Wishlist, Search, Profile, хэрэглэгчийн бүртгэл ба нэвтрэлт, хуваалцсан дизайн, статик файлуудыг хариуцна. `/shop/`-ийн жагсаалт `shop.views.CatalogView`-ийг ашигладаг.
- **`shop`** нь модель ба admin, барааны дэлгэрэнгүй ба CRUD, сагс, захиалга, newsletter, зөвлөмж, fixture, migration болон тестийг хариуцна. `media/products/` нь зураг upload хийхэд үүсэх боломжтой.

## 2. Бие даалт №1-ээс хийсэн өөрчлөлт

### Өмнөх зургаан хуудас ба нийтлэг хэсэг

| Хуудас, файл | Өмнөх байдал | Шинэ ажиллагаа, зорилго |
|---|---|---|
| Нүүр `pages/templates/pages/index.html` | Fall in the Wild, Best Seller картын агуулгыг HTML-д бичсэн. | `fall_collection` болон `bestseller_position`-оор ORM-оос карт уншина. Нүүрийн Best Seller эхний дөрвийг харуулна. Зураг, нэр дэлгэрэнгүй рүү орно. Зүрхээр хадгалж, Best Seller картаас сагсална. Hero, Mani System, Community хэсгийг авч явсан. |
| Shop All `pages/templates/pages/shop.html` | Ангилал болон барааг олон давталттай HTML-ээр бичсэн. | `CatalogView` нь ангиллын бүтээгдэхүүнийг `Prefetch`-ээр авч, `show_in_shop=True` барааг харуулна. Ангиллын гарчиг тусдаа шүүсэн жагсаалт руу явна. Зураг, нэр, зүрх, Add to Bag нь нэг барааны ID-тай холбогдоно. |
| Best Seller `pages/templates/pages/bestseller.html` | Статик карттай. | `bestseller_position` утгатай бүх барааг байрлал ба PK-аар жагсаана. Fixture дээр 16 карт гарна. Зураг, үнэ, нэр, хадгалах, сагслах ажиллагааг бодит бараатай холбосон. |
| Wishlist `pages/templates/pages/wishlist.html` | Жишээ бараатай, хэрэглэгч бүрийн хадгалсан өгөгдөл байгаагүй. | Session эсвэл хэрэглэгчийн профайлаас барааг гаргана. Зураг/нэрийг нээх, **BUY**-аар сагслах, **Remove** хийх, хоосон үед **Browse products** руу шилжих боломжтой. |
| Search `pages/templates/pages/search.html` | JavaScript хуудас дээрх бэлэн картын нэрийг л шүүдэг. | Сервер барааны нэр, тайлбар, ангиллын нэрээр хайна. Live хайлт зөвхөн картын хэсгийг солино. Enter-ээр бүтэн GET хайлт хийнэ. Анхны төлөвийг `search_position` удирдана. **×** нь нүүр рүү буцна. |
| Profile `pages/templates/pages/profile.html` | Жишээ имэйл/хаяг, түр DOM өөрчлөдөг JavaScript, нүүр рүү очдог гарах товч. | Нэр, имэйл, хаяг, маркетингийн зөвшөөрлийг тус тусын картаар харуулна. **Edit/Add** нь хадгалдаг форм нээнэ. **Sign out** нь POST-оор session дуусгана. Зүүн цэсний Orders болон Wishlist нь тусдаа хуудас руу шилжинэ. |
| Header `pages/templates/pages/header.html` | Wishlist нь `parcel.png` icon-тай, тусдаа сагсны icon байгаагүй. | Wishlist-д `Heart.svg`, сагсанд `parcel.png` хэрэглэсэн. Navbar-д тооны badge ба баруун drawer нэмсэн. **GEL**-ийг `#nailart`, **DIP POWDER**-ийг `#systems` руу холбоно. Search, Profile, лого, баннер, үндсэн цэсийг хадгалсан. |
| Footer `pages/templates/pages/footer.html` | Newsletter товч JavaScript alert харуулдаг. | **SUBSCRIBE** нь CSRF бүхий POST хүсэлтээр баталгаажсан имэйлийг давхардалгүй хадгалж, Django messages харуулна. **Order Tracking** нь Orders хуудас руу очно. Newsletter имэйл илгээх үйлчилгээ холбогдоогүй. |

### Шинээр нэмсэн HTML хуудас

| Файл | URL, ажиллагаа |
|---|---|
| `pages/templates/pages/login.html` | `/account/login/`. Username/password, Sign in, Create account холбоос, form error, `next`. |
| `pages/templates/pages/account_form.html` | `/account/register/` дээр Create account, `/profile/edit/` дээр Save. Хоёр формын нийтлэг загвар. |
| `pages/templates/pages/orders.html` | `/account/orders/`. Нэвтэрсэн хэрэглэгчийн захиалгын картууд, огноо, төлөв, барааны зураг/тоо/үнэ, нийт дүн. |
| `pages/templates/404.html` | Олдохгүй URL/объектын 404 хариу. Shop руу буцах холбоостой. |
| `shop/templates/shop/product_detail.html` | `/catalog/product/<pk>/`. Breadcrumb, зураг, үнэ, үлдэгдэл, тайлбар, тоо, Add to Bag, Wishlist, Shade/Finish, How to apply, AI зөвлөмж. Ruby Crush-д улаан өнгөний дээжтэй. |
| `shop/templates/shop/bag.html` | `/catalog/bag/`. JavaScript-гүй үед ашиглах бүтэн сагс. Drawer-тай ижил мөр, товч, дүн ашиглана. |
| `shop/templates/shop/checkout.html` | `/catalog/checkout/`. Хүргэлтийн форм, жагсаалт болон subtotal/shipping/total, demo мэдэгдэл, Place order. |
| `shop/templates/shop/manage.html` | `/catalog/manage/`. Эрхтэй ажилтны жагсаалт, Add product, Edit, Delete. |
| `shop/templates/shop/product_form.html` | `/catalog/manage/add/`, `/catalog/manage/<pk>/edit/`. Нэмэх/засах нэг multipart form, зураг, алдаа, Save product, Back to products. |
| `shop/templates/shop/product_confirm_delete.html` | `/catalog/manage/<pk>/delete/`. GET дээр баталгаажуулах хуудас, POST дээр устгал. Delete product болон Cancel. |

Ангиллын шинэ динамик URL `/catalog/category/<slug>/` нь одоо байгаа `shop.html`-ийг дахин ашигладаг. Дараах шинээр нэмсэн HTML файлууд нь дахин ашиглах хэсгүүд юм.

| Файл | Үүрэг |
|---|---|
| `pages/templates/pages/base.html` | HTML хүрээ, CSS, дундын header/footer, мэдэгдэл, гарчиг, CSS ба скриптийн block. |
| `pages/templates/pages/account_layout.html`, `account_styles.html` | Profile ба Orders-ийн дундын зүүн цэс, идэвхтэй хуудасны тэмдэглэгээ болон responsive загвар. |
| `pages/templates/pages/search_products.html` | Хайлтын карт эсвэл үр дүнгүй төлөв. `partial=1` үед энэ хэсгийг дангаар буцаана. |
| `shop/templates/shop/product_image.html` | Upload зураг, статик зураг, эсвэл лого гэсэн дарааллаар зураг сонгоно. |
| `shop/templates/shop/product_name.html`, `product_card_image.html` | Нэр болон зургийг дэлгэрэнгүйтэй холбож, картын зураг дээр зүрх байрлуулна. |
| `shop/templates/shop/add_to_bag.html`, `wishlist_button.html` | Сагслах ба хадгалах/хасах POST форм. Дэлгэрэнгүй дээр тоо сонгоно. Үлдэгдэлгүй үед **OUT OF STOCK** идэвхгүй. |
| `shop/templates/shop/bag_drawer.html`, `bag_lines.html` | Drawer-ийн HTML болон сагсны нийтлэг мөрүүд. **+/−**, **Remove**, **Checkout**, **Continue shopping**. |
| `pages/templates/pages/bag_styles.html`, `shop/templates/shop/checkout_styles.html`, `product_detail_styles.html` | Тусдаа хэв загварууд. CSS нь тухайн HTML-тай хамт ирэх тул шинэ хуудасны байршил, зурагны хэмжээ, badge нь `dynamic.css`-ийн хуучин хувилбараас хамаарахгүй. |

### Товч, icon, дизайны бусад өөрчлөлт

- **Зүрх ♡/♥** нь хадгалсан төлөвийг `aria-pressed`-ээр илэрхийлнэ. Карт, дэлгэрэнгүй болон зөвлөмжийн карт дээр ажиллана. Сагсны **parcel** icon дээр нийт ширхэгийн badge гарна. Drawer-ийн **×**, Escape болон гадна талд дарах нь drawer хаана.
- **Quantity, Add to Bag, BUY** нь барааг сагсанд оруулна. Drawer-ийн **+/−** нь нэгээр өөрчилж, **Remove** нь тухайн мөрийг устгана. **Checkout** нь захиалгын форм, **Place order** нь demo хадгалалт, **Back to bag** нь бүтэн сагс руу очно.
- **Sign in, Create account, Save, Sign out** нь Django auth болон профайлын формтой холбогдсон. Зүүн цэсний **Orders** ба **Wishlist** нь тусдаа хуудас нээнэ. **Manage products, Add product, Edit, Delete, Cancel** нь ажилтны эрхтэй урсгал.
- **How to apply** нь нээж/хаадаг дэлгэрэнгүй хэсэг. Ruby Crush-д өнгөний дээж ба ягаан, бадмаараг улаан өнгийн онцолсон загвар нэмсэн.
- Анхны `style.css`-ийг Git-ийн суурьтай тулгахад өөрчлөлтгүй. Үндсэн лого, зургууд, баннер, нүүрийн хэсгүүд, CSS grid/flex хэв загварыг хадгалсан. `dynamic.css` нь шинэ холбоос, форм, мэдэгдэл, профайл, картын зүрхэнд нэмэлт дүрэмтэй. `bag.js` ба `search.js` нь шинэ JavaScript. Ашиглагдаагүй `ten3.png`, `youtube.png`, `pages`-ийн хоосон модель/admin/test/migration scaffold-ыг цэвэрлэсэн.
- Source-д харагдах хуучин hamburger icon-д шинэ цэс нээх JavaScript байхгүй. Footer-ийн зарим мэдээллийн холбоос анхдагч дотоод anchor хэвээр.

## 3. Өгөгдлийн сан

Эх файл `shop/models.py`. Custom 8 модель бүгд автоматаар үүсэх `id: BigAutoField` үндсэн түлхүүр, `__str__()`, `Meta.ordering`-той. Django-ийн `auth.User` нь бүртгэл, нэвтрэлт, эрхийг удирдана. Хүснэгт бүрийн нэрийг доорх бодит тооллогод өгсөн.

### Model бүрийн талбар, зориулалт

| Model | Талбар ба зориулалт | Эрэмбэ ба `__str__` |
|---|---|---|
| `Category` | `name: CharField(80)` ангиллын нэр. `slug: SlugField, unique` URL нэр. `position: PositiveSmallIntegerField, 0` жагсаалтын байрлал. | `position, name`. Нэрийг буцаана. |
| `Product` | `category: ForeignKey` ангилал, `PROTECT`. `name: CharField(120)` барааны нэр. `slug: SlugField(120), unique` таних код. `description: TextField` тайлбар. `shade: CharField(60)` өнгө, `finish: CharField(60)` өнгөлгөө, `application: TextField` хэрэглэх заавар. `stock: PositiveIntegerField, 25` үлдэгдэл. `price: DecimalField(8,2)` нэгж үнэ, хамгийн бага нь `0.01`. `image: ImageField` upload зураг, `static_image: CharField(160)` статик зурагны зам, `image_alt: CharField(120)` зурагны тайлбар. `position: PositiveSmallIntegerField, 0` байрлал. `show_in_shop: BooleanField, True` Shop All-д харагдах эсэх, `fall_collection: BooleanField, False` нүүрийн Fall in the Wild-д оруулах эсэх. `bestseller_position`, `search_position: PositiveSmallIntegerField, nullable` тус тус Best Seller болон хайлтын анхны байрлал. | `position, pk`. Барааны нэрийг буцаана. |
| `CustomerProfile` | `user: OneToOneField(auth.User), CASCADE` эзэмшигч. `address: CharField(240)` хаяг. `marketing_email: BooleanField, False` маркетингийн имэйл зөвшөөрөл. `wishlist: ManyToManyField(Product)` хадгалсан бараа. | `user__username`. Хэрэглэгчийн нэрийг буцаана. |
| `NewsletterSubscription` | `email: EmailField, unique` newsletter захиалсан имэйл. `created_at: DateTimeField, auto_now_add` бүртгэсэн огноо. | `-created_at`. Хаягийг буцаана. |
| `Cart` | `user: OneToOneField(auth.User), CASCADE` нэг хэрэглэгчийн нэг сагс. `checkout_token: UUIDField, uuid4, editable=False` сагсны хувилбар. `created_at: DateTimeField, auto_now_add` үүссэн огноо. | `-created_at, -pk`. Сагсны эзнийг мөрөөр буцаана. |
| `CartItem` | `cart: ForeignKey(Cart), CASCADE` сагс. `product: ForeignKey(Product), CASCADE` бараа. `quantity: PositiveIntegerField, MinValueValidator(1)` ширхэг. `UniqueConstraint(cart, product)` нэг бараанд нэг мөр. | `pk`. Тоо болон барааны нэрийг буцаана. |
| `Order` | `user: ForeignKey(auth.User), PROTECT` эзэмшигч. `checkout_token: UUIDField, unique, editable=False, uuid4` захиалгын давхардлаас хамгаалах таних код. `address: CharField(240)` хүргэлтийн хаяг, `recipient: CharField(120)` хүлээн авагчийн бүтэн нэр, `email: EmailField`, `phone: CharField(30)` холбоо барих өгөгдөл. `city`, `country: CharField(80)` хот, улс, `postal_code: CharField(20)` ZIP. `status: CharField(12)` хүргэлтийн төлөв, анх `Pending`. `shipping: DecimalField(8,2), 0.00` хүргэлтийн үнэ. `payment_method: CharField(12)` төлбөрийн арга. `payment_status: CharField(16), unpaid` төлбөрийн төлөв. `created_at: DateTimeField, auto_now_add` захиалгын огноо. | `-created_at, -pk`. Захиалгын дугаар буцаана. `total` property нь хүргэлт болон мөрийн дүнг нэмнэ. |
| `OrderItem` | `order: ForeignKey(Order), CASCADE` захиалга. `product: ForeignKey(Product), SET_NULL` устгаж болох барааны холбоос. `name: CharField(120)` захиалах үеийн нэр. `price: DecimalField(8,2)` тухайн үеийн нэгж үнэ. `quantity: PositiveIntegerField, MinValueValidator(1)` тоо. | `pk`. Тоо болон нэр буцаана. `subtotal` property = `price × quantity`. |

`auth.User`-ийн үндсэн талбарууд `id`, `username`, `password` (hash), `first_name`, `last_name`, `email`, `last_login`, `date_joined`, `is_staff`, `is_active`, `is_superuser`, `groups`, `user_permissions`. `Group` нь нэр ба permission-ий холбоос, `Permission` нь нэр, codename, content type-тай. `CustomerProfile.wishlist`-ийн завсрын хүснэгтэд `id`, `customerprofile_id`, `product_id` болон хоёр FK-ийн хосын unique хязгаарлалт бий.

**Аман тайлбарт онцлох код.** Барааны үндсэн үнэ `DecimalField`-д байдаг. Захиалах үед нэр ба үнийг мөрөнд хуулдаг учраас каталог өөрчлөгдөх, бараа устахад түүхийн дүн өөрчлөгдөхгүй.

```python
# shop/models.py — OrderItem-ээс
product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
price = models.DecimalField(max_digits=8, decimal_places=2)
quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

@property
def subtotal(self):
    return self.price * self.quantity
```

`CASCADE` нь эцэг бичлэг устахад хамаарах мөрийг дагуулж устгана. `Category → Product`, `User → Order` дээр `PROTECT` хэрэглэж, бараатай ангилал болон захиалгатай хэрэглэгчийг устгахаас хамгаалсан. `OrderItem.product` дээр `SET_NULL` нь бараа устсан ч захиалгын мөрийг үлдээнэ. `NewsletterSubscription`-д бусад модель руу FK байхгүй.

### ERD

```mermaid
erDiagram
    AUTH_USER ||--o| CUSTOMER_PROFILE : profile
    AUTH_USER ||--o| CART : owns
    CATEGORY ||--o{ PRODUCT : contains
    CART ||--o{ CART_ITEM : contains
    PRODUCT ||--o{ CART_ITEM : selected
    AUTH_USER ||--o{ SHOP_ORDER : places
    SHOP_ORDER ||--o{ ORDER_ITEM : contains
    PRODUCT |o--o{ ORDER_ITEM : snapshot_reference
    CUSTOMER_PROFILE ||--o{ WISHLIST_LINK : saves
    PRODUCT ||--o{ WISHLIST_LINK : saved_in

    NEWSLETTER_SUBSCRIPTION {
        bigint id PK
        string email UK
        datetime created_at
    }
```

Mermaid ERD нь одоогийн custom schema-г харуулсан. Репозиторт байгаа [olive-june-erd.drawio](docs/olive-june-erd.drawio) нь өмнөх хувилбар бөгөөд `Cart`, `CartItem` болон шинэ stock/payment/status талбарууд тусгагдаагүй. [Word тайлан](docs/assignment-2-report.docx) мөн өмнөх хувилбар. Энэ материалд одоогийн schema-г ашиглав.

### Бодит бичлэгийн тоо

Локал `db.sqlite3`-г read-only нээн `COUNT(*)` ажиллуулсан агшин. `django_session` нь хүснэгтэд хадгалагдсан мөрийн тоо. Үүний зарим нь хугацаа дууссан байж болох тул идэвхтэй хэрэглэгчийн тоо гэж тайлбарлахгүй.

| Төслийн хүснэгт | Мөр | Django болон SQLite хүснэгт | Мөр |
|---|---:|---|---:|
| `shop_category` | 5 | `auth_user` | 5 |
| `shop_product` | 28 | `auth_group` | 0 |
| `shop_customerprofile` | 1 | `auth_group_permissions` | 0 |
| `shop_customerprofile_wishlist` | 1 | `auth_user_groups` | 0 |
| `shop_newslettersubscription` | 0 | `auth_user_user_permissions` | 0 |
| `shop_cart` | 1 | `auth_permission` | 56 |
| `shop_cartitem` | 1 | `django_admin_log` | 0 |
| `shop_order` | 2 | `django_content_type` | 14 |
| `shop_orderitem` | 4 | `django_migrations` | 23 |
| — | — | `django_session` | 8 |
| — | — | `sqlite_sequence` | 14 |

Таван ангиллын барааны тоо `systems` 4, `polish` 8, `pressons` 4, `care` 4, `nailart` 8. Хоёр захиалгын төлөв `pending` байсан. `sqlite_sequence` нь SQLite-ийн дотоод дугаарлалтын хүснэгт.

### Migration ба fixture

| Файл | Өөрчлөлт |
|---|---|
| `shop/migrations/0001_initial.py` | Category, Product, CustomerProfile, NewsletterSubscription, Order, OrderItem ба Wishlist холбоосын анхны бүтэц. |
| `0002_alter_order_checkout_token.py` | Checkout token-д `uuid4` default. |
| `0003_checkout_and_product_details.py` | Захиалгын холбоо/хүргэлтийн зарим талбар, төлбөрийн талбар, бүтээгдэхүүний өнгө, өнгөлгөө, заавар. |
| `0004_cart_stock_and_order_status.py` | Cart, CartItem, үлдэгдэл, захиалгын төлөв, утас, ZIP болон хүргэлтийн зардал. OrderItem.quantity-ийн төрлийг шинэчилсэн. |
| `0005_ruby_crush_details.py` | Ruby Crush-ийн хоосон өнгө, өнгөлгөө, зааврыг нөхөх data migration. Анхны ерөнхий тайлбар байгаа үед тайлбарыг баяжуулна. |

SQLite-д дээрх тав бүгд бүртгэгдэж хэрэглэгдсэн. `shop/fixtures/catalog.json` нь 5 ангилал, 28 бүтээгдэхүүн буюу 33 бичлэгтэй. `python manage.py loaddata catalog` командаар хоосон хөгжүүлэлтийн санд ачаалж болно. `shop/tests.py` тусдаа test database-д тус fixture-г ашиглана.

## 4. Django URL ба View

`config/urls.py` нь `pages.urls`-ийг `/`, `shop.urls`-ийг `/catalog/`, Django Admin-ийг `/admin/`-д холбодог. `shop/urls.py` нь `app_name = 'shop'`. Доорх хүснэгтэд төслийн өөрийн routes орсон. Django Admin дотоод URL-уудаа middleware/view-тэйгээ автоматаар үүсгэдэг. Хөгжүүлэлтийн `DEBUG=True` үед `/media/<path>` дүрэм нэмж зураг үйлчилдэг.

| Зам | URL нэр | View ба зориулалт |
|---|---|---|
| `/` | `home` | `pages.views.home`. Нүүрийн Fall, Best Seller өгөгдөл. |
| `/shop/` | `shop` | `CatalogView(ListView)`. Ангиллаар бүлэглэсэн Shop All. |
| `/bestseller/` | `bestseller` | `pages.views.bestseller`. Эрэмбэлсэн bestseller-үүд. |
| `/wishlist/` | `wishlist` | `pages.views.wishlist`. Session/профайлын хадгалсан бараа. |
| `/search/` | `search` | `pages.views.search`. Бүтэн эсвэл хэсэгчилсэн хайлт. |
| `/profile/` | `profile` | `pages.views.profile`. Өөрийн бүртгэлийн мэдээлэл, хаяг, маркетингийн тохиргоо. |
| `/profile/edit/` | `edit_profile` | `pages.views.edit_profile`. Хамгаалагдсан профайлын форм. |
| `/account/orders/` | `orders` | `pages.views.orders`. Нэвтэрсэн хэрэглэгчийн өөрийн захиалгын түүх. |
| `/account/register/` | `register` | `pages.views.register`. Хэрэглэгч үүсгэж нэвтрүүлнэ. |
| `/account/login/` | `login` | `AccountLoginView(LoginView)`. Нэвтрүүлж зочны сагс, wishlist шилжүүлнэ. |
| `/account/logout/` | `logout` | Django `LogoutView`. POST-оор session дуусгаж нүүр рүү очно. |
| `/catalog/category/<slug:slug>/` | `shop:category` | `category_detail`. Нэг ангиллын барааг Shop All загвараар харуулна. |
| `/catalog/product/<int:pk>/` | `shop:product` | `product_detail`. Нэг бараа ба AI санал. |
| `/catalog/product/<int:pk>/wishlist/` | `shop:toggle_wishlist` | `toggle_wishlist`. POST хадгалах/хасах. |
| `/catalog/manage/` | `shop:manage` | `ProductListView`. Ажилтны жагсаалт. |
| `/catalog/manage/add/` | `shop:product_create` | `ProductCreateView`. Форм, үүсгэлт. |
| `/catalog/manage/<int:pk>/edit/` | `shop:product_edit` | `ProductUpdateView`. Засах. |
| `/catalog/manage/<int:pk>/delete/` | `shop:product_delete` | `ProductDeleteView`. Баталгаажуулалт, POST устгал. |
| `/catalog/subscribe/` | `shop:subscribe` | `subscribe`. Newsletter POST. |
| `/catalog/bag/` | `shop:bag` | `bag_detail`. Бүтэн сагс. |
| `/catalog/bag/drawer/` | `shop:bag_drawer` | `bag_drawer`. `never_cache` бүхий drawer HTML. |
| `/catalog/bag/<int:pk>/` | `shop:change_bag` | `change_bag`. Нэмэх, хасах, устгах POST. |
| `/catalog/checkout/` | `shop:checkout` | `checkout`. Нэвтэрсэн хэрэглэгчийн форм, `place_order()` дуудлага. |
| `/admin/` | `admin:index` | Django Admin-ийн үндсэн хуудас. |

Function-based view-ийн жишээ `product_detail`, `search`, `checkout`. Class-based view-ийн жишээ `CatalogView(ListView)`, `AccountLoginView(LoginView)`, барааны CRUD-ийн `ListView/CreateView/UpdateView/DeleteView`. `return_to()` нь POST-ийн аюулгүй `next` замыг шалгана. `requested_quantity()` нь хэмжээг нэгтгэж шалгана. `place_order()` нь захиалгыг гүйлгээгээр хадгалдаг туслах функц.

`get_object_or_404(Product.objects.select_related('category'), pk=pk)` нь ID байхгүй үед 404. `category_detail()`-д ижил аргыг slug-тай хэрэглэнэ. `toggle_wishlist()` ба `change_bag()` мөн барааг энэ аргаар авна. `pages/templates/404.html`-ийг Django-ийн үндсэн 404 handler `DEBUG=False` горимд ашиглана. `shop/tests.py` бараа ба ангиллын алга болсон route дээр энэ template болон HTTP 404-ийг шалгадаг.

## 5. CRUD

| Үйлдэл | Холбогдох код | Тайлбар |
|---|---|---|
| Create | `shop:product_create`, `ProductCreateView`, `ProductForm`, `product_form.html` | Нэр, slug, ангилал, тайлбар, үнэ, үлдэгдэл, зураг, байрлал оруулна. Амжилттай үед жагсаалт руу redirect. |
| Read | `shop:manage`, `ProductListView`, `manage.html`, мөн `shop:product`, `product_detail.html` | Ажилтны удирдлагын жагсаалт ба нийтийн барааны дэлгэрэнгүй тусдаа. |
| Update | `shop:product_edit`, `ProductUpdateView`, `ProductForm`, `product_form.html` | Өмнөх утгыг формд харуулж POST-оор хадгална. |
| Delete | `shop:product_delete`, `ProductDeleteView`, `product_confirm_delete.html` | GET дээр баталгаажуулж, POST дээр устгана. Захиалгын хадгалсан нэр/үнэ үлдэнэ. |

`shop/forms.py`-ийн `ProductForm(ModelForm)` нь моделиос тэмдэгтийн урт, slug-ийн unique, үнэ хамгийн бага `0.01`, сөрөг бус үлдэгдэл болон `ImageField` баталгаажуулалтыг ашигладаг. `product_form.html`-д `enctype="multipart/form-data"`, `form.as_p`, `{% csrf_token %}` бий. `StaffProductMixin.form_valid()` нь Django messages-ээр амжилтыг мэдэгдэнэ.

```python
# shop/views.py — ажилтны хамгаалалтаас
class StaffProductMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Product
    success_url = reverse_lazy('shop:manage')

    def has_permission(self):
        return self.request.user.is_staff and super().has_permission()
```

Жагсаалтад `shop.view_product`, үүсгэх/засах/устгахад үүн дээр тухайн `add_product/change_product/delete_product` эрх хэрэгтэй. Нэвтрээгүй хэрэглэгч login руу чиглэнэ. Нэвтэрсэн боловч эрхгүй хэрэглэгч 403 авна. Template ч үйлдлийн холбоосыг permission-ээр шүүнэ. Сервер хүсэлт бүр дээр эрхийг давхар шалгана.

## 6. Хэрэглэгчийн систем

- **Register** нь Django `UserCreationForm`-оор username ба давхар оруулсан password-ыг шалгаж, `login(request, form.save())`-аар шууд нэвтрүүлнэ. **Login** нь `AccountLoginView`, **Logout** нь Django-ийн POST `LogoutView`. Бүртгүүлж/нэвтрэхэд зочны өгөгдөл шилжинэ.
- `config/settings.py`-д нууц үг хэрэглэгчийн мэдээлэлтэй хэт төстэй эсэх, хамгийн бага урт, түгээмэл эсэх, бүхэлдээ тоон эсэхийг шалгах 4 validator бий. Django auth нууц үгийг hash-аар хадгална.
- **Profile** нь `auth.User`-ээс нэр/имэйл, `CustomerProfile`-оос хаяг/маркетингийн зөвшөөрөл авна. `edit_profile()` нь `login_required` ба `ProfileForm` хэрэглэж имэйл, профайлыг нэг гүйлгээнд шинэчилнэ. Энэ нь хэрэглэгчийн нэр, нууц үг засах форм биш.
- **Wishlist**-ийн POST хүсэлт ID-аар барааг олно. Зочны ID жагсаалтыг session-д хадгална. Нэвтэрсэн хэрэглэгчийн хүсэлтийг өөрийн `CustomerProfile.wishlist` дээр гүйцэтгэнэ. `save_guest_wishlist()` зочны барааг тухайн хэрэглэгчийн M2M жагсаалтад нэмж, session түлхүүрийг арилгана. Код `shop/wishlist.py`, `shop/views.py`.
- Хэрэглэгчийн профайл, Wishlist, захиалгын түүхийг URL-ээр өгсөн дурын user ID-аар авдаггүй. Бүх хувийн query `request.user`-аар хязгаарлагдана.

## 7. Худалдааны систем

1. **Product Detail.** `product_detail()` нь барааг PK-аар олж, ангилалтай нь авч, зураг, үнэ, үлдэгдэл, тайлбар, өнгө/өнгөлгөө, хэрэглээ, тоо, зүрх ба AI зөвлөмжийг өгнө. Тоо сонгох дээд хэмжээ нь `min(stock, 99)`. Ruby Crush нь `polish1.webp`, Ruby red, Glossy, How to apply хэсэгтэй.
2. **Shopping Bag icon ба drawer.** `shopping()` context processor нь `cart_summary()`-аас нийт ширхэгийг авч `header.html`-д badge хэлбэрээр өгнө. Нийт ширхэг нь мөрийн тоо биш, мөр бүрийн ширхэгийн нийлбэр. `bag.js` нь icon дарахад native `dialog` нээж GET-ээр `bag_drawer.html` авна. Drawer доторх POST-ийн дараа HTML болон badge-ийг шинэчилнэ. JavaScript ажиллахгүй үед icon-ийн холбоос бүтэн `bag.html` руу орно.
3. **Нэмэх, хасах, устгах.** `change_bag()` нь бүтээгдэхүүний PK-аар POST хүлээнэ. `mode=add` эсвэл ердийн Add to Bag нь хэмжээг нэмнэ. `step=1/-1` нь нэгээр өөрчилнө. `quantity=0` нь устгана. Дээд хязгаар 99 ба тухайн бүтээгдэхүүний үлдэгдэл. Одоогийн тоо үлдэгдлээс их болсон үед хэрэглэгч тоог бууруулж чадна.
4. **Session → database.** Зочны сагс нь session-д `{product_id: quantity}`, wishlist нь ID жагсаалт хэлбэрээр хадгалагдана. Нэвтрэх/бүртгүүлэхэд `save_guest_cart()`, `save_guest_wishlist()` нь тухайн хэрэглэгчийн DB бичлэгүүдэд шилжүүлдэг. Нэг барааны зочны болон DB-ийн тооноос ихийг нь авдаг. Хадгалсан барааны жагсаалтыг M2M холбоогоор нэгтгэнэ. Амжилттай шилжилтийн дараа хуучин session түлхүүрийг цэвэрлэнэ.
5. **Тооцоо ба Checkout.** `cart_summary()` нь DB-ийн `Product.price × quantity`-аар мөрийн дүн, нийлбэр subtotal гаргана. Demo shipping `Decimal('0.00')`, total = subtotal + shipping. `checkout()` нэвтрэлтийг шаардаж, хоосон сагсыг буцаана. `CheckoutForm` нь нэр, овог, имэйл, утас, улс, хот, хаяг, ZIP, далд UUID token авна. Утасны зөвшөөрсөн тэмдэг ба 7–15 цифрийг шалгана. Нэр, овгийг `Order.recipient`-д нэгтгэнэ.
6. **Захиалга хадгалах.** `place_order()` нь `transaction.atomic` дотор хэрэглэгчийн cart token, дахин тооцсон сагс ба үлдэгдлийг шалгана. `stock__gte=quantity` нөхцөлтэй `F('stock') - quantity` update хийдэг. Нэг бараа хүрэлцэхгүй үед бүх захиалга ба өмнөх мөрийн үлдэгдлийн өөрчлөлт буцаагдана. `OrderItem`-д тухайн үеийн нэр, үнэ, тоог хадгалсны дараа сагсыг хоосолж token-ийг солино. Хуучин token эсвэл дахин submit нь давхар захиалга үүсгэхгүй.
7. **Түүх ба demo төлбөр.** Амжилттай бол `/account/orders/` руу очно. Orders нь зөвхөн нэвтэрсэн тухайн хэрэглэгчийн захиалгын дугаар, огноо, төлөв, нийт дүн, барааны зураг, тоо, үнийг харуулна. Бараа устсан бол мөрийн нэр, үнэ, тоо хадгалагдана. Шинэ захиалгыг `Pending`, төлбөрийг `Demo payment confirmed` гэж тэмдэглэнэ. Бодит банкны болон картын төлбөрийн холболт байхгүй.

**Гол файлууд** `shop/cart.py`, `shop/views.py`, `shop/forms.py`, `shop/models.py`, `shop/templates/shop/{product_detail,bag,bag_drawer,bag_lines,checkout}.html`, `pages/templates/pages/{header,profile}.html`, `pages/static/pages/bag.js`.

## 8. Хайлт ба ангилал

`pages.views.search()` нь `q` утгын захын хоосон зайг арилгаж, 120 тэмдэгтээр хязгаарлана. `Q(...) | Q(...) | Q(...)` нь барааны нэр, тайлбар, ангиллын нэр дотроос `icontains`-аар хайна. Хоосон үед `search_position`-тай барааг харуулж, үр дүнг 60 хүртэл хязгаарлана.

```python
# pages/views.py — серверийн хайлтаас
products = Product.objects.filter(
    Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query)
)
template = 'pages/search_products.html' if request.GET.get('partial') == '1' else 'pages/search.html'
```

`pages/static/pages/search.js` нь бичилтийг 200 мс хүлээж, өмнөх fetch-ийг `AbortController`-оор цуцална. `?q=…&partial=1` хүсэлтээр `search_products.html` хэсгийг авч DOM-д солино. Алдаа гарвал Enter дарж бүтэн хүсэлтээр хайхыг мэдэгдэнэ. `return_path` нь үр дүнгээс сагслах, wishlist өөрчлөхөд хайлтын query-г буцаах холбоост хадгална.

Ангиллын гарчиг `shop:category` руу slug дамжуулна. `category_detail()` ангиллыг `get_object_or_404`-өөр авч, `shop.html`-д ганцаар нь дамжуулдаг. Shop All нь `show_in_shop=True` нөхцөлтэй. Харин ангиллын тусдаа хуудас, хайлт нь түүнтэй ижил visibility нөхцөл нэмээгүй. Сайтын хайлт параметрт текстэн шүүлт ашигладаг. TF-IDF нь барааны зөвлөмжид ажилладаг.

## 9. AI Recommendation

**Зорилго.** Нэг барааны дэлгэрэнгүй дээр ижил төстэй барааг каталогоос санал болгож, хэрэглэгчид холбоотой бараа олоход тусална. `scikit-learn 1.10.0`-ийг локал ашигладаг.

**Оролт → боловсруулалт → гаралт.** Үзэж буй бараа болон бусад бараа бүрийн `ангиллын нэр + барааны нэр + тайлбар`-ыг нэг өгүүлбэр болгон нийлүүлнэ. TF-IDF нь тухайн бичвэрт илүү давтагддаг, нийт каталогт харьцангуй ховор үгэнд их жин өгдөг тоон вектор үүсгэнэ. Код нэг ба хоёр дараалсан үгийг (`ngram_range=(1, 2)`) авч, англи stop words-ыг шүүж, өргөлттэй үсгийг Unicode дүрмээр хэвийн болгоно. Cosine similarity нь хоёр векторын чиглэлийн ойролцоог `dot(A,B)/(‖A‖ × ‖B‖)`-аар хэмжинэ. Оноо өндөр байх тусам оруулсан текст илүү төстэй. Үзэж буй барааг нэр дэвшигчдээс хасаж, эерэг оноотой эхний дөрвийг буцаана.

### recommendations.py — бүтэн код

```python
def similar_products(product, candidates):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    if not candidates:
        return []

    products = [product, *candidates]
    texts = [f'{item.category.name} {item.name} {item.description}' for item in products]
    vectors = TfidfVectorizer(
        ngram_range=(1, 2), stop_words='english', strip_accents='unicode',
    ).fit_transform(texts)
    scores = cosine_similarity(vectors[0], vectors[1:]).ravel()
    ranked = sorted(zip(candidates, scores), key=lambda pair: pair[1], reverse=True)
    return [item for item, score in ranked if score > 0][:4]
```

### View ба template холболт

```python
# shop/views.py — product_detail() доторх хэсэг
candidates = Product.objects.select_related('category').exclude(pk=product.pk)
recommendations = []
recommendation_error = False
try:
    recommendations = similar_products(product, list(candidates))
except (ImportError, OSError, ValueError, RuntimeError):
    logger.exception('Could not recommend products for product %s', product.pk)
    recommendation_error = True
```

`product_detail()` нь `recommendations` болон `recommendation_error`-ийг `shop/templates/shop/product_detail.html`-д дамжуулна. Template нь `{% for product in recommendations %}`-оор зураг, нэр, үнийг харуулна. Тооцооны алдаатай бол «Recommendations are temporarily unavailable.» гэж гаргана. Саналын алдаанаас болж үндсэн бүтээгдэхүүний хуудас унахгүй. Эерэг санал байхгүй, алдаа ч байхгүй үед саналын хэсэг харагдахгүй.

### Ruby Crush дээр бодитоор хэмжсэн жишээ

Локал 28 барааны каталогоос `Ruby Crush` (PK 5) дээр 27 өөр барааг ижил TF-IDF тохиргоогоор тооцсон. Үзүүлсэн тоо нь cosine similarity, хувь биш. Оноо нь хэмжилтийнх бөгөөд одоогийн UI зөвхөн эрэмбэлсэн барааг гаргадаг.

| Байр | Санал болгосон бараа | Similarity |
|---:|---|---:|
| 1 | Long Lasting Polish | 0.317087 |
| 2 | Everyday Nail Art | 0.271455 |
| 3 | Best Nail Essentials | 0.266651 |
| 4 | Dark Academia | 0.264141 |

- **Давуу тал.** Гадаад API, API key, prompt шаардлагагүй. Каталогийн өгөгдлийг ашигладаг бөгөөд нэр, ангилал, тайлбар өөрчлөгдвөл дараагийн тооцоонд тусна. Дөрөв хүртэлх бодит барааг эрэмбэлнэ.
- **Хязгаарлалт.** Тайлбарын чанар, үгийн давхцлаас хамаарна. Худалдан авалтын түүх, зураг, утга ойролцоо боловч өөр үгсийг тусгайлан тооцоолдоггүй. Англи stop words ашигладаг. Шинэ хүсэлт бүрд каталогоор дахин тааруулдаг тул их каталогоор кэшлэх эсвэл урьдчилж тооцоолох шаардлага гарч болно.
- **Хадгалалт.** AI санал ба similarity оноог DB-д бичдэггүй. Код тухайн хүсэлтийн үеэр тооцоод template-д барааны жагсаалтыг өгнө.

## 10. Admin систем

`config/urls.py`-ийн `/admin/` нь Django-ийн үндсэн admin. `shop/admin.py`-д custom найман модель бүртгэлтэй. Django-ийн `User` ба `Group` нь Django auth admin-аар удирдагдана. Үйлдэл бүр admin-ийн эрхийн тохиргоог дагана.

| Admin model | Тохиргоо ба боломж |
|---|---|
| Category | Нэр, slug, байрлал. Slug-ийг нэрээс автоматаар санал болгоно. |
| Product | Нэр, ангилал, үнэ, үлдэгдэл, дэлгүүрт харагдах төлөв. Ангилал/харагдах эсэх/Fall collection шүүлт. Нэр ба тайлбараар хайх. Нэмэх, зураг upload хийх, засах, устгах, slug санал болгох. |
| CustomerProfile | Хэрэглэгч, маркетингийн зөвшөөрөл. Username/email-аар хайна, Wishlist-ийг `filter_horizontal`-оор өөрчлөх UI-тай. |
| NewsletterSubscription | Имэйл ба бүртгэсэн огноо, имэйлээр хайлт. |
| Cart | Эзэмшигч болон үүссэн огноо. Username-аар хайх, `CartItemInline`. |
| CartItem | Сагс, бараа, тоо. Username/барааны нэрээр хайлт. |
| Order | Дугаар, эзэмшигч, хүргэлтийн/төлбөрийн төлөв, огноо. Төлөвөөр шүүх, хэрэглэгч/хүлээн авагч/имэйл/хаягаар хайх. `list_editable=('status',)`-аар Pending, Processing, Shipped, Delivered өөрчилнө. `OrderItemInline`. |
| OrderItem | Захиалга, барааны хадгалсан нэр, тоо, үнэ. Нэрээр хайлт. |

`admin.py`-ийн `@admin.register` нь model-ийг бүртгэнэ. `list_display` багана, `list_filter` шүүлт, `search_fields` хайлт, `prepopulated_fields` slug санал, `TabularInline` эцэг бичлэг дээрх хүүхэд мөрийн харагдацыг удирдана.

## 11. Template, static, media ба responsive

- `base.html` нь `header.html`, `footer.html`, `bag_styles.html`-ийг `include`-ээр оруулна. Хуудаснууд `extends` хийж `title`, `content`, шаардлагатай үед `page_styles`, `scripts`, `body_attributes`-ийг override хийнэ. Search хуучин байрлалаа дагаж footer-гүй. Profile ба Orders нь `account_layout.html`-ийн дундын зүүн цэсийг ашиглана.
- `{% load static %}` нь зураг ба CSS/JS, `{% url 'shop:product' product.pk %}` нь нэртэй route, `{% csrf_token %}` нь POST форм. `for` нь бараа, ангилал, мэдэгдэл, захиалгын мөр. `if` нь хоосон төлөв, stock, auth, permission, саналтай эсэх.
- `date:"M j, Y"` Orders дээр огноо, `default` зурагны alt ба профайлын хоосон талбар, `floatformat:2` мөнгөн дүн, `linebreaksbr` бүтээгдэхүүний тайлбар, `lower|capfirst` нүүрийн картын нэрэнд ашиглагдана.
- `config/settings.py`-д `STATIC_URL='/static/'`, `STATIC_ROOT=BASE_DIR/'staticfiles'`, `MEDIA_URL='/media/'`, `MEDIA_ROOT=BASE_DIR/'media'`. `collectstatic` нь app-ийн static эхийг цуглуулна. WhiteNoise-ийн `CompressedManifestStaticFilesStorage` нь хэштэй static нэр ашиглана. Upload зураг `ImageField(upload_to='products/')`-оор media-д орно. `config/urls.py` нь локал `DEBUG=True` үед media-г үйлчилнэ.
- `style.css`-ийн navbar, барааны карт, footer нь Flexbox/Grid ашигладаг. Detail ба checkout нь desktop-д хоёр баганатай, `760px`-ээс доош нэг багана. Checkout форм `440px`-ээс доош нэг багана. Profile ба Orders нь `account_styles.html`-д зүүн цэс, баруун агуулгатай grid ашиглаж, `690px`-ээс доош нэг багана болно. Drawer нь `min(100%, 440px)` өргөн, хөдөлгөөн багасгах системийн тохиргоог дэмжинэ. Браузерийн харагдацыг тус бүр зураг авч баталгаажуулаагүй.

## 12. Аюулгүй байдал

- `load_dotenv(BASE_DIR / '.env')` нь орчны тохиргоог уншиж, `SECRET_KEY = os.environ['DJANGO_SECRET_KEY']`-аар түлхүүрийг авна. `.gitignore` нь `.env`, DB, media, static build, venv, Python cache-ыг хасна. `.env.example` нь тохируулгын нэр ба орлуулах жишээг агуулна. AI гадаад API key ашиглахгүй.
- `CsrfViewMiddleware` болон `csrf_token` нь бүртгэл, login/logout, профиль, CRUD, newsletter, wishlist, bag, checkout POST формыг хамгаална. Drawer Fetch POST нь формын `FormData`-аас CSRF token-ийг хамт илгээнэ. CSRF-гүй сагсны POST 403 буцаах тесттэй.
- `LoginRequiredMixin`, `PermissionRequiredMixin`, `is_staff`, модель тус бүрийн эрх нь ажилтны CRUD-д үйлчилнэ. `login_required` нь checkout, Orders болон профайл засварт үйлчилнэ. Зочин wishlist болон сагсны өөрчлөлтийг өөрийн session-д хадгална.
- `request.user`-аар захиалга, cart, профайл тусгаарлагдана. Checkout token нь сагсны хувилбарыг баталгаажуулна. Барааны үнэ, үлдэгдэл, дүнг сервер тооцож, ирүүлсэн дүн дээр тулгуурладаггүй. `return_to()` нь зөвшөөрөгдсөн host/scheme доторх redirect-ийг ашиглана. `ALLOWED_HOSTS` тохируулгатай. Энэ тайлан нь локал код ба тестийн шалгалт, production аюулгүй байдлын аудит биш.

## 13. Системийн туршилт

PowerShell дээр `venv\Scripts\python.exe` ашиглан Orders, Profile-ийн өөрчлөлтийн дараа шалгалтыг дахин ажиллуулсан. `-B` нь шалгалтын үеэр Python bytecode үүсгэхгүй.

| Команд | Бодит үр дүн |
|---|---|
| `python manage.py check` | `System check identified no issues (0 silenced).` |
| `python manage.py makemigrations --check --dry-run` | `No changes detected`. Хүлээгдэж буй model migration байхгүй. |
| `python manage.py test -v 1` | `Found 17 test(s).`, `Ran 17 tests in 14.573s`, `OK`. **17 амжилттай, 0 амжилтгүй.** Түр SQLite сан үүсгэж, миграц, fixture хэрэглээд устгасан. |

### `shop/tests.py` дэх 17 тест

| Тест | Шалгасан ажиллагаа |
|---|---|
| `test_previous_pages_and_fixture` | Өмнөх зургаан route HTML ба shared CSS-тай. Fixture 5 ангилал, 28 бараа. Shop All 20, Best Seller 16 карт. |
| `test_search_reads_database_and_keeps_full_return_url` | Хэсэгчилсэн хайлт зөв тохирсон бараа буцаана, бүтэн HTML shell гаргахгүй, буцах query хадгална. |
| `test_navbar_uses_parcel_png_for_bag` | Navbar сагсны icon нь `parcel.png`. |
| `test_detail_displays_real_recommendations` | Ruby Crush-ийн CSS, өнгө, заавар, үлдэгдэл, тоо, AI санал. Dark Academia саналд орж, өөрөө өөрийгөө санал болгохгүй. |
| `test_recommendation_failure_keeps_detail_available` | Зөвлөмжийн `ValueError`-ийг зориудаар үүсгэхэд log, алдааны мэдэгдэл гарч, бүтээгдэхүүний хуудас ачаалагдана. |
| `test_missing_product_and_category_render_custom_404` | Байхгүй PK, slug хоёр тусгай 404 template ба 404 status буцаана. |
| `test_new_customer_can_register_sign_out_and_sign_in` | Бүртгэл ба автоматаар нэвтрэх, гарах, буруу credential татгалзах, зөв нэвтрэлт Profile руу очих. |
| `test_bag_checkout_and_order_history_preserve_price` | Сагсны GET өөрчлөлт 405, тоо хязгаар, нэвтрэх шаардлага, хуучин token, давхар POST, серверийн үнэ, demo order хадгалалт, үлдэгдэл, хоосолсон сагс, бараа устсан үеийн түүх, checkout style. |
| `test_bag_drawer_increases_decreases_and_removes_a_product` | Badge 2 гарах, 3 болгож нэмэх, 2 болгож бууруулах, устгахад 0 болж нуугдах, drawer style HTML-д ирэх, DB мөр арилах. |
| `test_stock_shortage_preserves_cart_and_rolls_back_other_stock` | Нэг бараа хүрэлцэхгүй үед захиалга үүсэхгүй, өмнөх барааны stock өөрчлөлтийг буцааж, сагс хадгална. |
| `test_other_users_cannot_checkout_or_view_each_others_orders` | Өөр хэрэглэгчид сагс хоосон харагдах, бусдын checkout token хүчингүй байх, бусдын захиалга харагдахгүй байх. |
| `test_orders_have_a_separate_protected_page_and_profile_has_no_bag_link` | Orders нь нэвтрэлт шаардана. Profile дээр Orders холбоос гарч, View bag болон захиалгын жагсаалт гарахгүй. Хоёр хуудасны загвар HTML-д ачаалагдана. |
| `test_wishlist_and_profile_belong_to_current_user` | Wishlist хадгалах/хасах, өөрийн хаяг, имэйл, маркетингийн форм хадгалагдах. |
| `test_guest_wishlist_and_bag_transfer_at_sign_in` | Зочны wishlist, сагс нэвтрэхэд тухайн хэрэглэгчийн M2M болон CartItem-д шилжих. |
| `test_newsletter_validates_and_deduplicates_email` | Хүчингүй имэйлийг татгалзах, том/жижиг үсгээр давхардсан имэйлийг нэг болгож хадгалах. |
| `test_bag_rejects_post_without_csrf` | CSRF token-гүй POST → HTTP 403. |
| `test_staff_crud_and_upload` | Нэвтрээгүй үед redirect, эрхгүй хэрэглэгч ба эрх оноогоогүй staff-д 403. Эрхтэй үед үнэ баталгаажуулалт, зураг upload, үүсгэх, засах, устгах. |

**Илэрсэн асуудал, шалгалтын хүрээ.** Энэ удаагийн автомат ажиллуулалтаар алдаа илрээгүй. Stock дуусах, хуучин token, буруу login, CSRF байхгүй, AI exception зэрэг нь зориудаар туршсан сөрөг нөхцөлүүд. Checkout, drawer болон detail хуудасны CSS хариу HTML-д байгаа эсэхийг тест шалгасан. CSS-ийн дэлгэц дээр буух байдал, JavaScript-ийн бүрэн browser automation, нийтийн deployment, төлбөрийн gateway-г энэ ажиллуулалт хамраагүй.

## 14. Багшийн Бие даалт №2-ын шаардлагын биелэлт

| Хэсэг | Шаардлага | Төлөв | Нотлох файл, тайлбар |
|---|---|---|---|
| 3.1 | Virtual environment, `requirements.txt` | Хангасан | `venv/` дээр Python/Django ажиллуулсан. `requirements.txt`, `pyproject.toml`. |
| 3.1 | Төсөл ба app-ууд тусгаарлах | Хангасан | `config/`, `pages/`, `shop/`. `config/settings.py`. |
| 3.1 | Static/media тохиргоо | Хангасан | `config/settings.py` storage ба URL/root. `config/urls.py` хөгжүүлэлтийн media. `Product.image`. |
| 3.1 | Нууцыг `.env`-д хадгалж Git-ээс хасах | Хангасан | `config/settings.py` env уншина. `.env.example`, `.gitignore`. Локал AI-д API key шаардахгүй. |
| 3.2 | 3-аас доошгүй model, FK + M2M/OneToOne | Хангасан | `shop/models.py`-д 8 custom model ба гурван төрлийн холбоо бий. |
| 3.2 | Зөв field төрөл | Хангасан | `shop/models.py`-д Char/Text/Slug/Image/Decimal/DateTime/Integer/UUID. |
| 3.2 | `__str__()` ба Meta ordering | Хангасан | `shop/models.py`-ийн 8 custom model. |
| 3.2 | Migration үүсгэж, ажиллуулж, файл хадгалах | Хангасан | `shop/migrations/0001–0005`, SQLite-ийн migration бүртгэл. Dry-run шинэ migration илрүүлээгүй. |
| 3.2 | Бүх model admin-д | Хангасан | `shop/admin.py`-д custom 8 model. Django auth-д User/Group. |
| 3.2 | 10–15-аас доошгүй туршилтын бичлэг | Хангасан | `shop/fixtures/catalog.json` 33 бичлэг, үүнээс 28 бараа. |
| 3.2 | ERD | Хэсэгчлэн хангасан | Энэ материалд одоогийн ERD бий. `docs/olive-june-erd.drawio` өмнөх хувилбар тул сагс болон сүүлийн талбаруудыг дутуу үзүүлдэг. |
| 3.2 | Зөвшөөрөгдсөн SQL DB | Хангасан | `config/settings.py` SQLite ашиглана. |
| 3.3 | App бүрийн URL-ийг `include()`-ээр холбох | Хангасан | `config/urls.py` нь `pages.urls`, `shop.urls`-ийг include хийдэг. |
| 3.3 | Нэртэй URL ба `{% url %}` | Хангасан | `pages/urls.py`, `shop/urls.py` дахь бүх custom path нэртэй, дотоод хуудасны холбоосууд `url` ашигладаг. Admin/media нь Django-ийн дүрэм. |
| 3.3 | Хоёроос доошгүй динамик route | Хангасан | `shop/urls.py`-ийн slug-тай ангилал, PK-тай дэлгэрэнгүй, CRUD, Wishlist, bag route. |
| 3.3 | `get_object_or_404` ба өөрийн 404 | Хангасан | `shop/views.py`, `pages/templates/404.html`, `shop/tests.py`. |
| 3.4 | 5-аас доошгүй хуудасны view, FBV/CBV | Хангасан | `pages/views.py`, `shop/views.py`. Өмнөх 6 хуудас ажилладаг, ListView болон CRUD CBV орсон. |
| 3.4 | Нэг бүрэн CRUD | Хангасан | Барааны create/read/update/delete. `shop/views.py`, `shop/urls.py`, `shop/forms.py`, `shop/templates/shop/`. |
| 3.4 | Хайлт эсвэл шүүлт | Хангасан | `pages/views.py`-ийн хайлт, `shop/views.py`-ийн ангилал, `search.js`. |
| 3.4 | ModelForm, validation, CSRF, messages | Хангасан | `shop/forms.py`, `product_form.html`, `shop/views.py`, `base.html`. |
| 3.4 | Auth нэмэлт оноо, өөрчлөлтийн view хамгаалах | Хангасан | `pages/views.py`, `pages/urls.py`, `shop/views.py`. Бүртгэл/Login/Logout, ажилтны CRUD ба checkout/profile edit хамгаалалт. Зочны session-ийн сагс, Wishlist-д өөрчлөх боломжтой. |
| 3.5 | `base.html`, `extends`, дундын navbar/footer | Хангасан | `base.html` ба шинэ/өмнөх templates. Search, Profile нь өмнөх байрлалдаа тохируулан зарим block-ийг зориуд солино. |
| 3.5 | `load static`, `for`, `if` болон filters | Хангасан | `index.html`, `shop.html`, `profile.html`, `product_image.html`. `date`, `default`, `floatformat`, `linebreaksbr` бодитоор ашигладаг. `truncatewords` эцсийн загварт ашиглагдахгүй. |
| 3.5 | Responsive Flexbox/Grid | Хангасан | `style.css`, `dynamic.css`, `bag_styles.html`, `checkout_styles.html`, `product_detail_styles.html`. |
| 3.5 | Mobile, tablet, desktop дээр зөв харагдах | Хэсэгчлэн хангасан | Тохирсон CSS breakpoint, баганын байрлал бий. Энэ шалгалтаар гурван viewport-ыг тус бүр браузераар баталгаажуулаагүй. |
| 4 | Дор хаяж нэг бодит AI функц | Хангасан | `shop/recommendations.py`-ийн TF-IDF + cosine, Ruby Crush дээр бодит оноо хэмжсэн. |
| 4 | AI-г view дуудаж template-д үр дүн гаргах | Хангасан | `shop/views.py` `product_detail()` → `product_detail.html`. |
| 4 | API key-г env-д хадгалах, алдаа боловсруулах | Хангасан | Локал сан ашигладаг тул API key болон timeout шаардахгүй. `shop/views.py` `try/except`, message, log. `shop/tests.py` алдааны төлөв шалгана. |
| 4 | Загвар, хэрэглээ, хязгаарлалтыг баримтжуулах | Хангасан | `shop/recommendations.py`, энэ материалын 9-р хэсэг. Prompt ашиглаагүй. |
| 4 | AI үр дүнг DB-д хадгалах нэмэлт оноо | Хангаагүй, нэмэлт | `shop/recommendations.py` тооцоод буцаана. `shop/models.py`-д үр дүнгийн хүснэгт байхгүй. |

## 15. Дүгнэлт

Анхны зургаан хуудас болон дэлгүүрийн үндсэн хэв загвар дээр Django ORM-той каталог, ажилтны CRUD, auth, Wishlist, хайлт, session/DB хосолсон сагс, demo checkout, тусдаа Orders хуудас, admin, AI зөвлөмж хэрэгжүүлсэн. Каталогт 28 бодит жишээ бараа байна. Үнэ, үлдэгдэл, захиалгын өөрчлөлт сервер талд баталгааждаг. Захиалгын түүх тухайн үеийн үнийг хадгалдаг. Төслийн 17 автомат тест бүгд амжилттай.

Энэ төслөөр тайлбарлаж харуулах чадвар нь Django App зохион байгуулалт, модель холбоо ба migration, reusable template, эрх хамгаалалт, серверийн validation, form/CSRF, fetch, SQLite transaction, test fixture, мөн текстийг TF-IDF вектор болгон cosine similarity-гаар эрэмбэлэх ажил юм.

Цаашид одоогийн схемаар draw.io эхийг шинэчлэх, responsive харагдацыг бодит браузерийн хэд хэдэн хэмжээнд шалгах, AI саналын чанарыг илүү олон жишээгээр хэмжих боломжтой. Хэрэв туршилтын дэлгүүрээс бодит худалдаа руу өргөжүүлэх бол төлбөр, хүргэлт, захиалгын мэдэгдлийн бодит үйлчилгээ тусад нь хэрэгжинэ.
