أولًا: الموردون Supplier
- id
- name
- address
- opening_balance
- status = (جاري / متوقف)
- created_at
- updated_at

ثانيًا: العملاء Customer
- id
- name
- address
- opening_balance
- status = (جاري / متوقف)
- created_at
- updated_at

ثالثًا: الملاك Owner
- id
- name
- address
- opening_balance
- status = (جاري / متوقف)
- created_at
- updated_at

رابعًا: الأصناف Item
- id
- name
- wholesale_price
- retail_price
- purchase_price
- fair_price
- opening_qty
- opening_value
- current_qty (يحسب أو يحدّث بطريقة صحيحة)
- printable = True/False إن لزم
- created_at
- updated_at

خامسًا: أنواع المصروفات ExpenseType
- id
- name
- status
- created_at
- updated_at

سادسًا: السندات المالية Voucher
أريد توحيد السندات في جدول واحد بدل تكرار جداول كثيرة، مع دعم:
- سند قبض عميل
- سند صرف عميل
- سند قبض مورد
- سند صرف مورد
- سند قبض مالك
- سند صرف مالك
- سند صرف مصروفات

الحقول:
- id
- voucher_number
- voucher_type = (قبض / صرف)
- party_type = (مورد / عميل / مالك / مصروف)
- supplier nullable FK
- customer nullable FK
- owner nullable FK
- expense_type nullable FK
- date
- amount
- notes
- created_by
- created_at
- updated_at

مع Validation يضمن أن الطرف المختار يتوافق مع party_type، وألا يتم تعبئة أكثر من طرف في نفس الحركة.

سابعًا: اليومية JournalEntry
- id
- entry_number
- date
- entry_type
- reference_no
- description
- debit
- credit
- related_voucher nullable FK
- related_invoice nullable FK
- created_at

ويجب أن يتم إنشاء قيود اليومية تلقائيًا عند إنشاء:
- فاتورة بيع
- سند قبض
- سند صرف

ثامنًا: فاتورة البيع SalesInvoice
رأس الفاتورة:
- id
- invoice_number
- date
- customer FK
- sale_type = (جملة / تجزئة)
- subtotal
- discount
- net_total
- cash_paid
- remaining
- notes
- created_by
- created_at
- updated_at

تاسعًا: تفاصيل فاتورة البيع SalesInvoiceItem
- id
- invoice FK
- item FK
- qty
- price
- discount
- line_total
- packages_count





admin / admin12345
accountant / accountant123
entry / entry12345
viewer / viewer12345