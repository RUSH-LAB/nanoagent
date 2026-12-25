# WooCommerce app, the shop owner's side

Folder apps/woocommerce, branch app-shopping. The app's docstring, which has the sources, rules, own choices and data form:

WooCommerce from the side of the shop's owner, through the tools of lockon-n/woocommerce-mcp.

The tools have the names and arguments of https://github.com/lockon-n/woocommerce-mcp at efdbe05a (version 1.0.6), a connector to
WooCommerce's REST API, which the benchmark Toolathlon uses. It says MIT but has no licence file, so nothing is copied from it:
every description in connector.json is ours. WooCommerce's own MCP server has only three general tools, which find and run
"abilities". Of the 55 tools these 25 are for the daily work on products, orders, customers, coupons and sales; left out are the
batches, tags, totals by kind, shipping, taxes, payments, settings, webhooks and the system, and what another tool does as well.

The fields are those of https://woocommerce.github.io/woocommerce-rest-api-docs/, and the rules those of that page and of these under
https://woocommerce.com/document/, all read on 2026-12-25:

  * managing-orders/order-statuses/: Processing, Completed and On hold take the items out of the stock; Cancelled and Failed put
    them back. ``set_paid`` makes an order Processing;
  * woocommerce-refunds/: a refund is automatic (``refundPayment``), through the payment method, or only recorded, and then the owner
    has to return the money; cash on delivery and checks have no automatic one. Units refunded go back to the stock, an amount
    alone does not. Only when all is refunded does the order become Refunded. Changing the status refunds nobody;
  * the REST API's server-computed refunds: a line is refunded by ``quantity``, with its tax, or by ``refund_total``, tax included; an
    ``amount`` is at least what the lines come to and at most what is left of the order;
  * coupon-management/: codes are the same in capitals or not, a coupon cannot be used from its expiry date on, and the minimum
    spend is at most the maximum.

Different here, and so ours:

  * a list says how many there are in all; the connector drops that. An order shows its notes, which no tool of its lists;
  * a search takes any word, in a product's name, SKU, descriptions or variations, and gives those with the most words, best first,
    or in the order asked for;
  * the sales report's sums are WooCommerce's (includes/admin/reports/class-wc-report-sales-by-date.php, trunk): of orders that are
    Processing, On hold, Completed or Refunded; ``total_sales``, ``total_tax`` and ``total_shipping`` are after refunds, and ``net_sales`` is
    the first less the other two. Ours is that all counts on the day the order was made, refunds too; that an amount refunded for no
    line counts for goods, shipping and tax alike; and that units exclude the refunded ones, all those of a Refunded order. No day
    after today counts. A week is the last seven days, today with them;
  * the low stock report, which the REST API does not have: published products and variations whose stock is counted and at most their
    ``low_stock_amount``, or the store's.

Not documented, and so ours:

  * "now" is midnight at the start of the run's date, in the shop's time zone, as all times are;
  * ``set_paid`` does so to an order that is Pending, On hold, Failed or Cancelled. An order becomes paid with Processing, cash on
    delivery only with Completed;
  * between Processing, On hold and Completed no stock moves, and what an order took of a stock not counted then is nothing.
    ``date_completed`` goes when a Completed order gets another status than Refunded;
  * a coupon keeps its count of uses under a new code, and a new coupon starts at none;
  * Pending also puts items back. An order that needs more than there is, without backorders, is refused, and so is a change of a
    Refunded order. The status Refunded given by hand to a paid order records a refund of all that is left, without stock or money;
  * a new order has the prices of the day and the store's one ``tax``, wherever it goes, and the customer's addresses unless given. Its
    lines cannot be changed later;
  * a sale price must be below the regular one, and an empty one ends the sale;
  * an unpaid order cannot be refunded. The last units of a line get all that is left of it;
  * no note is written and no email sent by the shop itself; a category's products are also those of the categories in it;
  * a product or coupon deleted without ``force`` is in the trash, and in no list.

The data has all prices as text, "12.50": ``store`` (``name``, ``url``, ``currency``, maybe ``low_stock_amount``, else 2, and ``tax``: ``label``,
``percent`` and ``on_shipping``), and maybe ``categories``, ``products``, ``reviews``, ``customers``, ``coupons`` and ``orders``. The constants below name
every field. A product of the type variable has ``variations`` with prices and stock of their own. An order has what was bought
(``line_items``, each with its ``subtotal`` before and ``total`` after discounts, and ``total_tax``), ``shipping_lines``, ``fee_lines``, ``coupon_lines``
with their ``discount``, ``refunds`` and ``notes``. ``customer_id`` 0 is a guest. A line's ``taken``, the units it holds of the stock, is its unrefunded
ones when the status takes stock and the stock is counted, unless given. A coupon's ``used_in``, the ids of the orders it was used in,
is needed only when its code was another one then. Not given but counted are prices now, stock status, totals of orders, units
sold, ratings, products in a category and uses of a coupon.

## Tools

- `woo_products_list`: List or search the shop's products with price, stock, sales and categories, by status, category, SKU, price, sale or stock. Shows one page and the number of all.
- `woo_products_get`: Get one product by its ID: prices, sale, stock, description, categories and units sold.
- `woo_products_create`: Add a new product to the shop, with its name, price, stock and categories. It is published at once unless status says draft.
- `woo_products_update`: Change a product: price, sale, stock quantity, status, categories or description. The prices and stock of single variations cannot be changed.
- `woo_products_delete`: Delete a product: into the trash, or for good with force.
- `woo_products_variations_list`: List the variations of a product, such as sizes and colors, with the price, stock and SKU of each. Shows one page and the number of all.
- `woo_products_categories_list`: List the product categories with their IDs and how many published products each has. Shows one page and the number of all.
- `woo_products_categories_create`: Add a product category.
- `woo_products_reviews_list`: List customers' reviews and ratings of products, newest first. Shows one page and the number of all.
- `woo_orders_list`: List the shop's orders, newest first, by status, customer, product or date, with items, addresses, totals and refunds. Shows one page and the number of all.
- `woo_orders_get`: Get one order by its ID: items, addresses, payment, totals, refunds and notes.
- `woo_orders_create`: Create an order for a customer, such as one by phone, at today's prices, with tax as the shop charges it. A customer's saved addresses are used when none are given. Coupons cannot be applied.
- `woo_orders_update`: Change an order's status (mark it completed or shipped, put it on hold, cancel it), its addresses, customer or payment.
- `woo_orders_notes_create`: Add a note to an order, for the shop only or for the customer, who then gets it by email.
- `woo_orders_refunds_create`: Refund an order, all or in part. Give lineItems, an amount, or both. Units given by quantity go back to the stock; an amount alone changes no stock. When all is refunded the order becomes refunded.
- `woo_customers_list`: List or search the shop's customers by name, email or address. Shows one page and the number of all.
- `woo_customers_get`: Get one customer by ID: name, email, billing and shipping address.
- `woo_customers_update`: Change a customer's name, email or addresses. Orders already made keep theirs.
- `woo_coupons_list`: List the shop's coupons and discount codes, with their limits, expiry and how often each was used. Shows one page and the number of all.
- `woo_coupons_create`: Create a coupon or discount code: a percentage or an amount off, with an expiry date, limits and the products it is for.
- `woo_coupons_update`: Change a coupon: its amount, expiry date, limits or products.
- `woo_coupons_delete`: Delete a coupon, for good unless force is false.
- `woo_reports_sales`: Sales report for a period: revenue, net sales, orders, items, tax, shipping, discounts and refunds, in all and by day or month. Default: today.
- `woo_reports_top_sellers`: Best-selling products of a period, by units sold. Default: the last 7 days. Shows one page and the number of all.
- `woo_reports_low_stock`: Products and variations, of those whose stock is counted, that are low or out of stock, lowest first, to reorder. Shows one page and the number of all.

## Example data

```python
from datetime import date
D=date(2026,3,2)
def data():
    P=lambda i,n,p,**k:{"id":i,"name":n,"type":"simple","status":"publish","date_created":"2025-06-01T10:00:00","regular_price":p,**k}
    B=lambda f,l,c="Austin",**k:{"first_name":f,"last_name":l,"address_1":"5 Oak St","city":c,"state":"TX","postcode":"78701","country":"US",**k}
    L=lambda i,p,n,q,s,t=None,x="0.00",**k:{"id":i,"name":n,"product_id":p,"quantity":q,"subtotal":s,"total":t or s,"total_tax":x,**k}
    return {"store":{"name":"Corner Goods","url":"https://shop.example.com/","currency":"USD","low_stock_amount":3,"tax":{"label":"Sales tax","percent":8.25,"on_shipping":False}},
    "categories":[{"id":10,"name":"Clothing","slug":"clothing"},{"id":11,"name":"T-Shirts","slug":"t-shirts","parent":10},{"id":12,"name":"Mugs & Cups","slug":"mugs"},{"id":13,"name":"Empty","slug":"empty"}],
    "products":[
      P(1,"Blue Mug","12.50",sku="MUG-B",manage_stock=True,stock_quantity=20,categories=[12],short_description="A ceramic café mug"),
      P(2,"Red Mug","14.00",sku="MUG-R",manage_stock=True,stock_quantity=2,categories=[12],sale_price="10.00"),
      P(3,"Cap","20.00",sku="CAP",manage_stock=True,stock_quantity=0,backorders="notify",categories=[10],sale_price="15.00",date_on_sale_from="2026-03-10T00:00:00"),
      {"id":4,"name":"Logo T-Shirt","type":"variable","status":"publish","date_created":"2025-07-01T10:00:00","categories":[11],"variations":[
        {"id":41,"attributes":[{"name":"Size","option":"S"}],"regular_price":"25.00","manage_stock":True,"stock_quantity":5,"sku":"TS-S"},
        {"id":42,"attributes":[{"name":"Size","option":"M"}],"regular_price":"27.00","manage_stock":True,"stock_quantity":1,"sku":"TS-M","sale_price":"22.00"}]},
      P(5,"Gift Card","50.00",tax_status="none"),
      P(6,"Old Poster","8.00",status="draft",stock_status="outofstock")],
    "reviews":[{"id":1,"product_id":1,"date_created":"2026-01-05T09:00:00","status":"approved","reviewer":"Ann","review":"Great","rating":5},{"id":2,"product_id":1,"date_created":"2026-02-05T09:00:00","status":"approved","reviewer":"Bo","review":"Chipped","rating":2},{"id":3,"product_id":2,"date_created":"2026-02-06T09:00:00","status":"hold","reviewer":"Cy","review":"?","rating":1}],
    "customers":[{"id":100,"email":"ann@example.com","first_name":"Ann","last_name":"Lee","date_created":"2025-08-01T10:00:00","billing":B("Ann","Lee",email="ann@example.com"),"shipping":B("Ann","Lee")},{"id":101,"email":"bo@example.com","first_name":"Bo","last_name":"Diaz","date_created":"2025-09-01T10:00:00"}],
    "coupons":[{"id":200,"code":"SPRING10","discount_type":"percent","amount":"10","date_created":"2026-01-01T00:00:00","date_expires":"2026-04-01T00:00:00","usage_limit":100},{"id":201,"code":"5off","discount_type":"fixed_cart","amount":"5.00","date_created":"2025-01-01T00:00:00","product_ids":[42]}],
    "orders":[
      {"id":300,"status":"processing","date_created":"2026-02-27T15:00:00","customer_id":100,"billing":B("Ann","Lee"),"payment_method":"stripe","payment_method_title":"Credit card","date_paid":"2026-02-27T15:01:00",
       "line_items":[L(1,1,"Blue Mug",3,"37.50","33.75","2.78"),L(2,4,"Logo T-Shirt - S",1,"25.00","22.50","1.86",variation_id=41)],"shipping_lines":[{"id":3,"method_title":"Flat rate","total":"6.00"}],"coupon_lines":[{"id":4,"code":"spring10","discount":"6.25"}],"notes":[{"id":5,"author":"Corner Goods","date_created":"2026-02-27T15:02:00","note":"Paid","customer_note":False}]},
      {"id":301,"status":"on-hold","date_created":"2026-03-01T09:00:00","customer_id":0,"billing":B("Gus","Kim"),"payment_method":"bacs","line_items":[L(1,2,"Red Mug",2,"20.00",x="1.65")]},
      {"id":302,"status":"completed","date_created":"2026-02-10T09:00:00","customer_id":101,"billing":B("Bo","Diaz"),"payment_method":"cod","payment_method_title":"Cash on delivery","date_paid":"2026-02-12T09:00:00","date_completed":"2026-02-12T09:00:00","line_items":[L(1,1,"Blue Mug",4,"50.00",x="4.13")],"refunds":[{"id":9,"date_created":"2026-02-14T09:00:00","amount":"13.53","reason":"broken","line_items":[{"id":1,"quantity":1,"total":"12.50","total_tax":"1.03"}]}]},
      {"id":303,"status":"cancelled","date_created":"2026-02-28T09:00:00","customer_id":101,"billing":B("Bo","Diaz"),"line_items":[L(1,5,"Gift Card",1,"50.00")]},
      {"id":304,"status":"pending","date_created":"2026-03-01T20:00:00","customer_id":100,"billing":B("Ann","Lee"),"line_items":[L(1,4,"Logo T-Shirt - M",2,"44.00",x="3.63",variation_id=42)]}]}
```
