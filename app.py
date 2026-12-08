import streamlit as st
import pandas as pd
import io
import os
import re
import json
import unicodedata
import html as html_lib
import streamlit.components.v1 as components
 
# লোগো ফাইলের নাম চেক করা
logo_path = "logo.jpg"
if not os.path.exists(logo_path):
    logo_path = "images (1).jpeg"
if not os.path.exists(logo_path):
    logo_path = "logo.png"
 
# ১. পেজ সেটিংস
st.set_page_config(
    page_title="Bigganbaksho Order Converter", 
    layout="wide", 
    page_icon=logo_path if os.path.exists(logo_path) else "🚀"
)
 
# ২. CSS ডিজাইন (বিশাল বোল্ড কমলা টাইটেল)
st.markdown("""
    <style>
    .main-title { 
        text-align: center; color: #FF6600; font-size: 65px; font-weight: 800; 
        margin-top: -100px; margin-bottom: 15px; line-height: 1.1; 
    }
    .developer-text { text-align: center; font-style: italic; font-size: 19px; color: #555; }
    .slogan-text { text-align: center; font-size: 32px; font-weight: 800; color: #000; margin-top: 20px; }
    .vision-text { text-align: center; font-size: 22px; color: #444; margin-bottom: 40px; }
    .upload-label { font-size: 20px; font-weight: bold; color: #333; margin-bottom: 10px; }
    </style>
    """, unsafe_allow_html=True)
 
if os.path.exists(logo_path):
    st.image(logo_path, width=130)
 
st.markdown('<div class="main-title">Bigganbaksho Order Converter</div>', unsafe_allow_html=True)
st.markdown('<div class="developer-text">Web App Developed By-Shujoy Shaha</div>', unsafe_allow_html=True)
st.markdown('<div class="slogan-text">ম্যানুয়েল কাজের দিন শেষ, বিজ্ঞানবাক্সে বাংলাদেশ</div>', unsafe_allow_html=True)
st.markdown('<div class="vision-text">অন্যরকম বাংলাদেশের স্বপ্ন নিয়ে</div>', unsafe_allow_html=True)
st.markdown("---")
 
# ৩. টেক্সট ক্লিন করার ফাংশন
def normalize_text(text):
    if not text: return ""
    text = str(text).strip()
    text = re.sub(r'[\u200b-\u200d\uFEFF]', '', text) # অদৃশ্য ক্যারেক্টার রিমুভ
    text = unicodedata.normalize('NFC', text)  # 'য়', 'ড়' ইত্যাদি একেক জায়গায় একেকভাবে টাইপ হয়, সেটা একরকম করা
    return text
 
def match_key(text):
    """নাম মিলানোর জন্য key: en dash/em dash -> '-', এক্সট্রা স্পেস বাদ, ছোট হাতের অক্ষর।
    তাই 'Focus challenge – English Version' আর 'Focus Challenge - English Version' একই ধরা হবে।"""
    t = normalize_text(text)
    t = re.sub(r'[\u2010-\u2015\u2212]', '-', t)  # সব রকম ড্যাশ -> সাধারণ হাইফেন
    t = re.sub(r'\s*-\s*', ' - ', t)              # হাইফেনের দুই পাশে স্পেস একরকম
    t = re.sub(r'\s+', ' ', t).strip()
    return t.casefold()
 
# ৪. প্রোডাক্ট ও প্যাকেজ ম্যাপিং
# ম্যাপিং এখন কোডে না, mapping.json ফাইলে থাকে। বাম পাশের প্যানেল থেকে যে কেউ এডিট করতে পারবেন।
MAPPING_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mapping.json")
 
# mapping.json না থাকলে এগুলো দিয়ে শুরু হবে (বাম পাশে ওয়েবসাইটের নাম, ডান পাশে গুগল শীটের নাম)
DEFAULT_PRODUCTS = {
    "আলোর ঝলক": "ALOR JHALAK",
    "চুম্বকের চমক": "CHUMBAKER CHAMAK",
    "তড়িৎ তাণ্ডব": "TARIT TANDOB",
    "রসায়ন রহস্য": "RASHAYON RAHOSSHO",
    "অদ্ভুত মাপজোখ": "ODVUT MAPJOKH",
    "ট্যানগ্রাম": "MAGNETIC TANGRAM",
    "পঞ্চম শ্রেণি": "CLASS FIVE Kit",
    "ফোকাস চ্যালেঞ্জ": "FOCUS CHALLENGE- BANGLA VERSION",
    "ফোকাস চ্যালেঞ্জ কিট": "FOCUS CHALLENGE- BANGLA VERSION",
    "মজার পেরিস্কোপ": "MOJAR PERISCOPE",
    "Mystery of Chemistry": "MYSTERY OF CHEMISTRY",
    "Amazing Electricity": "AMAZING ELECTRICITY",
    "Fun with Measurement": "FUN WITH MEASUREMENT",
    "Magic of Magnet": "MAGIC OF MAGNET",
    "Color of Light": "COLOR OF LIGHT",
    "Focus Challenge": "FOCUS CHALLENGE- ENGLISH VERSION",
    "Focus challenge – English Version": "FOCUS CHALLENGE- ENGLISH VERSION",
    "মহাকাশের জগৎ": "MOHAKASHER JAGAT",
    "ব্রেইন বুস্টার": "Brain Booster",
    "ব্রেইন বুস্টার ২": "Brain Booster-2",
    "ব্রেইন বুস্টার-২": "Brain Booster-2",
    "ব্রেইন বুস্টার 2": "Brain Booster-2",
    "Brain Booster 2": "Brain Booster-2",
    "Power Of Personality": "Power Of Personality",
    "BABY VISION BOOSTER 1": "BABY VISION BOOSTER 1",
    "BABY VISION BOOSTER 2": "BABY VISION BOOSTER 2",
    "BABY VISION BOOSTER 3": "BABY VISION BOOSTER 3",
    "ছোটদের Memory & Brain Booster – প্রোগ্রাম ফি (৩ মাস)": "ছোটদের Memory & Brain Booster – প্রোগ্রাম ফি (৩ মাস)",
}
 
# প্যাকেজ (প্রতিটা প্রোডাক্ট আলাদা স্লটে বসবে)
DEFAULT_PACKAGES = {
    "ব্রেইন ডেভেলপমেন্ট প্যাকেজ": ["MAGNETIC TANGRAM", "FOCUS CHALLENGE- BANGLA VERSION", "Brain Booster"],
    "Little Genius Package": ["CHUMBAKER CHAMAK", "MOHAKASHER JAGAT", "MOJAR PERISCOPE"],
    "জুনিয়র সায়েন্টিস্ট প্যাকেজ": ["ALOR JHALAK", "CHUMBAKER CHAMAK", "TARIT TANDOB", "RASHAYON RAHOSSHO", "ODVUT MAPJOKH"],
    "Baby vision booster Package": ["BABY VISION BOOSTER 1", "BABY VISION BOOSTER 2", "BABY VISION BOOSTER 3"],
}
 
def load_config():
    if os.path.exists(MAPPING_FILE):
        try:
            with open(MAPPING_FILE, encoding="utf-8") as f:
                data = json.load(f)
            return dict(data.get("products", {})), dict(data.get("packages", {}))
        except Exception as e:
            st.sidebar.error(f"mapping.json পড়া যায়নি, ডিফল্ট লিস্ট ব্যবহার হচ্ছে: {e}")
    return dict(DEFAULT_PRODUCTS), {k: list(v) for k, v in DEFAULT_PACKAGES.items()}
 
def save_config(products, packages):
    with open(MAPPING_FILE, "w", encoding="utf-8") as f:
        json.dump({"products": products, "packages": packages}, f, ensure_ascii=False, indent=2)
 
def config_json(products, packages):
    return json.dumps({"products": products, "packages": packages}, ensure_ascii=False, indent=2).encode("utf-8")
 
MAPPING, BUNDLES = load_config()
 
# ===== বাম পাশের প্যানেল: প্রোডাক্ট ও প্যাকেজ দেখা / এডিট করা =====
COL_WEB = "ওয়েবসাইটের নাম"
COL_SHEET = "গুগল শীটের নাম"
COL_PKG = "প্যাকেজের নাম (ওয়েবসাইট)"
COL_ITEM = "প্রোডাক্ট (শীটের নাম)"
 
if "editor_ver" not in st.session_state:
    st.session_state.editor_ver = 0
ver = st.session_state.editor_ver
 
with st.sidebar:
    st.header("📦 প্রোডাক্ট ম্যাপিং")
    st.caption("ওয়েবসাইটের নাম কোন নামে গুগল শীটে যাবে, এখানে দেখুন ও বদলান। "
               "নতুন লাইন যোগ করতে টেবিলের নিচে ➕ চাপুন, মুছতে লাইন সিলেক্ট করে 🗑️ চাপুন। "
               "শেষে **সেভ করুন** চাপতে ভুলবেন না।")
 
    tab_prod, tab_pkg, tab_backup = st.tabs(["প্রোডাক্ট", "প্যাকেজ", "ব্যাকআপ"])
 
    with tab_prod:
        prod_df = pd.DataFrame(list(MAPPING.items()), columns=[COL_WEB, COL_SHEET])
        edited_prod = st.data_editor(
            prod_df, num_rows="dynamic", hide_index=True,
            key=f"prod_editor_{ver}",
            column_config={
                COL_WEB: st.column_config.TextColumn(COL_WEB, required=True),
                COL_SHEET: st.column_config.TextColumn(COL_SHEET, required=True),
            },
        )
 
    with tab_pkg:
        st.caption("প্রতিটা লাইনে প্যাকেজের একটা প্রোডাক্ট। একই প্যাকেজের নাম কয়েক লাইনে লিখলে সেগুলো ঐ প্যাকেজের ভিতরে যাবে, লাইনের ক্রম অনুযায়ী স্লটে বসবে।")
        pkg_rows = [(p, it) for p, items in BUNDLES.items() for it in items]
        pkg_df = pd.DataFrame(pkg_rows, columns=[COL_PKG, COL_ITEM])
        edited_pkg = st.data_editor(
            pkg_df, num_rows="dynamic", hide_index=True,
            key=f"pkg_editor_{ver}",
            column_config={
                COL_PKG: st.column_config.TextColumn(COL_PKG, required=True),
                COL_ITEM: st.column_config.TextColumn(COL_ITEM, required=True),
            },
        )
        st.markdown("**প্যাকেজ ভেঙে কী কী হচ্ছে (সেভ করা লিস্ট):**")
        for p, items in BUNDLES.items():
            with st.expander(f"{p} → {len(items)}টা প্রোডাক্ট"):
                for i, it in enumerate(items, 1):
                    st.write(f"{i}. {it}")
 
    if st.button("💾 সেভ করুন", type="primary"):
        new_products, new_packages, problems = {}, {}, []
        for _, r in edited_prod.iterrows():
            w = normalize_text(r.get(COL_WEB, "") or "")
            s_ = normalize_text(r.get(COL_SHEET, "") or "")
            if not w and not s_:
                continue
            if not w or not s_:
                problems.append(f"প্রোডাক্ট লাইনে একটা ঘর খালি: '{w or s_}'")
                continue
            if w in new_products and new_products[w] != s_:
                problems.append(f"'{w}' দুইবার আছে, শেষেরটা ({s_}) রাখা হলো")
            new_products[w] = s_
        for _, r in edited_pkg.iterrows():
            p = normalize_text(r.get(COL_PKG, "") or "")
            it = normalize_text(r.get(COL_ITEM, "") or "")
            if not p and not it:
                continue
            if not p or not it:
                problems.append(f"প্যাকেজ লাইনে একটা ঘর খালি: '{p or it}'")
                continue
            new_packages.setdefault(p, []).append(it)
        try:
            save_config(new_products, new_packages)
            st.session_state.save_msg = ("ok", "সেভ হয়েছে ✅", problems)
        except Exception as e:
            st.session_state.save_msg = ("err", f"সেভ করা যায়নি: {e}", problems)
        st.session_state.editor_ver += 1
        st.rerun()
 
    if "save_msg" in st.session_state:
        kind, msg, problems = st.session_state.pop("save_msg")
        (st.success if kind == "ok" else st.error)(msg)
        for p in problems:
            st.warning(p)
 
    with tab_backup:
        st.caption("সার্ভার রিস্টার্ট হলে এখানে করা পরিবর্তন মুছে যেতে পারে। "
                   "তাই বড় পরিবর্তনের পর ব্যাকআপ ডাউনলোড করে রাখুন, দরকার হলে আবার আপলোড করুন।")
        st.download_button("⬇️ ব্যাকআপ ডাউনলোড (mapping.json)", data=config_json(MAPPING, BUNDLES),
                           file_name="mapping.json", mime="application/json")
        restore = st.file_uploader("ব্যাকআপ ফাইল আপলোড করে ফেরত আনুন", type=["json"], key=f"restore_{ver}")
        if restore is not None:
            try:
                data = json.loads(restore.getvalue().decode("utf-8"))
                save_config(dict(data["products"]), {k: list(v) for k, v in data["packages"].items()})
                st.session_state.save_msg = ("ok", "ব্যাকআপ থেকে ফেরত আনা হয়েছে ✅", [])
                st.session_state.editor_ver += 1
                st.rerun()
            except Exception as e:
                st.error(f"এই ফাইলটা ঠিক না: {e}")
 
# মিলানোর জন্য key আগে থেকে তৈরি করে রাখা
MAPPING_KEYS = {match_key(k): v for k, v in MAPPING.items()}
BUNDLE_KEYS = {match_key(k): v for k, v in BUNDLES.items()}
 
def find_bundle(raw_name):
    """প্যাকেজ খোঁজা। আগে হুবহু মিল, না পেলে প্যাকেজের পুরো নাম আইটেমের নামের ভিতরে আছে কিনা।
    (আগের মতো 'raw_name in bundle_name' আর চেক করা হয় না, কারণ তাতে ছোট নাম ভুল করে প্যাকেজ হয়ে যেতে পারত)"""
    key = match_key(raw_name)
    if key in BUNDLE_KEYS:
        return BUNDLE_KEYS[key]
    for b_key, b_items in BUNDLE_KEYS.items():
        if b_key in key:
            return b_items
    return None
 
def map_product(raw_name):
    """সিঙ্গেল প্রোডাক্টের শীটের নাম। না পেলে None।"""
    return MAPPING_KEYS.get(match_key(raw_name))
 
def to_tsv(df):
    """গুগল শীটে পেস্ট করার মতো টেক্সট: কলাম ট্যাব দিয়ে আলাদা, প্রতিটা অর্ডার এক লাইনে, হেডার ছাড়া।"""
    def cell(v):
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return ""
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        return re.sub(r'[\t\r\n]+', ' ', str(v)).strip()
    return "\n".join("\t".join(cell(v) for v in row) for row in df.itertuples(index=False))
 
def copy_button(text, label="📋 সব অর্ডার কপি করুন"):
    """ক্লিক করলে লেখাটা ক্লিপবোর্ডে কপি হবে।"""
    payload = json.dumps(text)
    components.html(f"""
    <button id="cp" style="background:#FF6600;color:#fff;border:none;border-radius:8px;
        padding:10px 22px;font-size:17px;font-weight:700;cursor:pointer;font-family:sans-serif;">
        {html_lib.escape(label)}</button>
    <span id="msg" style="margin-left:12px;font-family:sans-serif;font-size:15px;color:#1a7f37;"></span>
    <script>
    const text = {payload};
    const btn = document.getElementById("cp"), msg = document.getElementById("msg");
    function fallback() {{
        const ta = document.createElement("textarea");
        ta.value = text; ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.focus(); ta.select();
        let ok = false; try {{ ok = document.execCommand("copy"); }} catch (e) {{}}
        document.body.removeChild(ta); return ok;
    }}
    function done(ok) {{
        msg.style.color = ok ? "#1a7f37" : "#c00";
        msg.textContent = ok ? "✅ কপি হয়েছে! এখন গুগল শীটে গিয়ে Ctrl+V চাপুন" : "কপি হয়নি, নিচের ফাইল ডাউনলোড করে নিন";
    }}
    btn.addEventListener("click", () => {{
        if (navigator.clipboard && window.isSecureContext) {{
            navigator.clipboard.writeText(text).then(() => done(true), () => done(fallback()));
        }} else {{ done(fallback()); }}
    }});
    </script>
    """, height=60)
 
def clean_phone(phone):
    if not phone: return ""
    p = str(phone).strip()
    if p.endswith('.0'): p = p[:-2]
    if p.startswith('880'): p = '0' + p[3:]
    if p.startswith('+880'): p = '0' + p[4:]
    if not p.startswith('0') and len(p) > 5: p = '0' + p
    return p
 
# ৫. মেইন প্রসেসিং অংশ
st.markdown('<p class="upload-label">ওয়েবসাইটের এক্সেল ফাইলটি আপলোড করুন</p>', unsafe_allow_html=True)
uploaded_file = st.file_uploader("", type=['xlsx', 'csv'], label_visibility="collapsed")
 
if uploaded_file:
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file, dtype={'Phone (Billing)': str, 'Order Number': str})
        else:
            df = pd.read_excel(uploaded_file, dtype={'Phone (Billing)': str, 'Order Number': str})
        
        df = df.fillna("")
        grouped = df.groupby('Order Number', sort=False)
        final_data = []
        unmapped = {}  # ম্যাপিং-এ নেই এমন প্রোডাক্ট -> কোন কোন অর্ডারে
        
        for order_id, group in grouped:
            first_row = group.iloc[0]
            first_n = normalize_text(first_row.get('First Name (Billing)', ''))
            last_n = normalize_text(first_row.get('Last Name (Billing)', ''))
            full_name = f"{first_n} {last_n}".strip()
            phone_num = clean_phone(first_row.get('Phone (Billing)', ''))
            
            discount_val = first_row.get('Cart Discount Amount', "")
            try:
                if discount_val == "" or float(discount_val) == 0: discount_val = ""
            except: discount_val = ""
 
            row_dict = {
                "Name": full_name, "Contact Number": phone_num,
                "Address": first_row.get('Address 1&2 (Billing)', ''),
                "District": first_row.get('City (Billing)', ''),
                "Sub District": "", "Total Amount": "", 
                "Shipping Charge": first_row.get('Order Shipping Amount', 0),
                "Discount": discount_val, "Invoice ID": order_id,
                "Order Collector": "", "Source": "Website Bigganbaksho.com",
                "AD ID": first_row.get('Customer Note', ''),
                "Profession": "", "Class": "", "Age": "", "User Name": "", "Birth Date": ""
            }
            
            slot = 1
            for _, item in group.iterrows():
                raw_name = normalize_text(item.get('Item Name', '')).replace('- additional', '').strip()
                qty = item.get('Quantity (- Refund)', 0)
 
                bundle_items = find_bundle(raw_name)
                if bundle_items:
                    # প্যাকেজ: প্রতিটা প্রোডাক্ট আলাদা স্লটে
                    for b_item in bundle_items:
                        if slot <= 15:
                            row_dict[f"Product Name-{slot}"] = b_item
                            row_dict[f"Product Price-{slot}"] = ""
                            row_dict[f"Product QTY-{slot}"] = qty
                            slot += 1
                else:
                    # সাধারণ প্রোডাক্ট
                    final_name = map_product(raw_name)
                    if final_name is None:
                        final_name = raw_name
                        unmapped.setdefault(raw_name, []).append(str(order_id))
                    if slot <= 15:
                        row_dict[f"Product Name-{slot}"] = final_name
                        row_dict[f"Product Price-{slot}"] = ""
                        row_dict[f"Product QTY-{slot}"] = qty
                        slot += 1
            
            final_data.append(row_dict)
            
        output_columns = [
            "Name", "Contact Number", "Address", "District", "Sub District", 
            "Total Amount", "Shipping Charge", "Discount", "Invoice ID", 
            "Order Collector", "Source", "Product Name-1", "Product Price-1", "Product QTY-1",
            "Profession", "Class", "Age", "User Name", "Birth Date", "AD ID",
            "Product Name-2", "Product Price-2", "Product QTY-2",
            "Product Name-3", "Product Price-3", "Product QTY-3",
            "Product Name-4", "Product Price-4", "Product QTY-4",
            "Product Name-5", "Product Price-5", "Product QTY-5",
            "Product Name-6", "Product Price-6", "Product QTY-6",
            "Product Name-7", "Product Price-7", "Product QTY-7",
            "Product Name-8", "Product Price-8", "Product QTY-8",
            "Product Name-9", "Product Price-9", "Product QTY-9",
            "Product Name-10", "Product Price-10", "Product QTY-10",
            "Product Name-11", "Product Price-11", "Product QTY-11",
            "Product Name-12", "Product Price-12", "Product QTY-12",
            "Product Name-13", "Product Price-13", "Product QTY-13",
            "Product Name-14", "Product Price-14", "Product QTY-14",
            "Product Name-15", "Product Price-15", "Product QTY-15"
        ]
        
        result_df = pd.DataFrame(final_data).reindex(columns=output_columns, fill_value="")
        result_df.index = result_df.index + 1
        st.success(f"সফলভাবে {len(result_df)} টি অর্ডার প্রসেস করা হয়েছে!")
 
        # ম্যাপিং-এ নেই এমন প্রোডাক্ট থাকলে সতর্ক করা
        if unmapped:
            lines = "\n".join(f"- **{name}** (অর্ডার: {', '.join(ids)})" for name, ids in unmapped.items())
            st.warning("⚠️ এই প্রোডাক্টগুলো ম্যাপিং-এ নেই, ওয়েবসাইটের নামেই বসানো হয়েছে। "
                       "গুগল শীটে পেস্ট করার আগে চেক করুন, আর বাম পাশের **প্রোডাক্ট ম্যাপিং** প্যানেলে যোগ করে সেভ করুন, তারপর ফাইলটা আবার আপলোড করুন:\n\n" + lines)
 
        st.dataframe(result_df)
 
        # নিচে বামে কপি বাটন: ক্লিক করলে সব অর্ডার (হেডার ছাড়া) কপি হবে, সরাসরি গুগল শীটে পেস্ট করা যাবে
        copy_button(to_tsv(result_df))
 
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            result_df.to_excel(writer, index=False, sheet_name='Orders')
            workbook  = writer.book
            worksheet = writer.sheets['Orders']
            text_format = workbook.add_format({'num_format': '@'})
            worksheet.set_column('B:B', 20, text_format)
 
        st.download_button(label="গুগল শীট ফাইল ডাউনলোড করুন", data=output.getvalue(), 
                           file_name="Bigganbaksho_Final_Orders.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        
    except Exception as e:
        st.error(f"Error: {e}")
 
