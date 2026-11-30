import base64
import json
import os
import pandas as pd
import streamlit as st

# إعداد صفحة الويب
st.set_page_config(
    page_title="لوحة التحكم المركزية بالمكتبة المركزية - جامعة تيبازة",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ================= إعدادات الروابط والملفات =================
SHEET_CSV_URL = "رابط_جوجل_شيت_الخاص_بك_هنا_منتهي_بـ_export?format=csv"
APPSHEET_URL = (
    "https://www.appsheet.com/template/AppDef?appName=SNDL_Database_Tipaza-598055636"
    "&appId=ec3aa90e-d891-465a-97bc-a31a4d25b6ad&quickStart=False#UX.Views.Feuille%201"
)


def get_pending_requests_count(csv_url: str) -> int:
  """يحسب عدد الطلبات التي يكون فيها عمود Status فارغاً في Google Sheets."""
  if not csv_url or "رابط_جوجل_شيت" in csv_url:
    return 0
  try:
    df = pd.read_csv(csv_url)
    if "Status" in df.columns:
      s = df["Status"].astype(str).str.strip()
      is_blank = df["Status"].isna() | (s == "") | (s.str.lower() == "nan")
      return int(df[is_blank].shape[0])
  except Exception:
    return 0
  return 0


def set_bg_hack(image_file):
  if os.path.exists(image_file):
    with open(image_file, "rb") as f:
      data = f.read()
    encoded = base64.b64encode(data).decode()
    css = f"""
        <style>
        .stApp {{
            background-color: #225c68;
            background-image: linear-gradient(rgba(34, 92, 104, 0.45), rgba(34, 92, 104, 0.45)), url("data:image/png;base64,{encoded}");
            background-size: 55% auto;
            background-repeat: no-repeat;
            background-position: center;
            background-attachment: fixed;
        }}

        /* تقليص المسافة بين الأعمدة */
        [data-testid="stHorizontalBlock"] {{
            gap: 2px !important;
        }}

        [data-testid="column"] {{
            min-width: 0 !important;
            padding: 0 2px !important;
        }}

        /* تخصيص إطار تسجيل الدخول */
        .stForm {{
            background-color: rgba(255, 255, 255, 0.95);
            padding: 25px !important;
            border-radius: 15px !important;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            max-width: 380px !important;
            margin: 0 auto !important;
        }}

        /* تصميم البطاقات: 75mm عرض × 15mm ارتفاع باللون الأبيض */
        .platform-card {{
            background-color: #ffffff !important;
            padding: 2px 10px;
            border-radius: 8px;
            box-shadow: 0 3px 8px rgba(0,0,0,0.18);
            width: 75mm !important;
            height: 15mm !important;
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 8px;
            border: 1px solid rgba(0,0,0,0.12);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }}
        .platform-card:hover {{
            background-color: #f8f9fa !important;
            transform: translateY(-2px);
            box-shadow: 0 5px 12px rgba(0,0,0,0.25);
        }}

        /* دفع بطاقات العمود الأيمن إلى أقصى اليمين وبطاقات العمود الأيسر إلى أقصى اليسار */
        .card-right {{
            margin-left: auto !important;
            margin-right: 0 !important;
        }}
        .card-left {{
            margin-left: 0 !important;
            margin-right: auto !important;
        }}

        /* تنسيق الأيقونة والنص داخل البطاقة المدمجة */
        .card-content {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            width: 100%;
            height: 100%;
            text-decoration: none !important;
        }}
        .card-icon {{
            font-size: 16px;
            margin-right: 6px;
            flex-shrink: 0;
            line-height: 1;
        }}
        .card-title {{
            font-weight: bold;
            font-size: 12.5px;
            color: #111111 !important;
            text-align: right;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            flex: 1;
            line-height: 1.2;
        }}

        /* زر طلبات التسجيل الجديدة مع العداد */
        .requests-btn {{
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 8px;
            background-color: #ffffff;
            color: #111111 !important;
            text-decoration: none !important;
            font-weight: bold;
            font-size: 14px;
            padding: 8px 12px;
            border-radius: 8px;
            border: 1px solid rgba(0,0,0,0.15);
            box-shadow: 0 3px 8px rgba(0,0,0,0.18);
            transition: transform 0.2s ease, background-color 0.2s ease;
            min-height: 54px;
            width: 100%;
        }}
        .requests-btn:hover {{
            background-color: #f8f9fa;
            transform: translateY(-1px);
        }}
        .requests-badge {{
            background-color: #c0392b;
            color: #ffffff;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 13px;
            font-weight: 800;
        }}

        /* تلوين زر Popover (إضافة جديد) باللون الأحمر وتنسيقه */
        div[data-testid="stPopover"] button {{
            background: linear-gradient(135deg, #c0392b, #962d22) !important;
            color: #ffffff !important;
            font-weight: bold !important;
            font-size: 18px !important;
            border-radius: 8px !important;
            border: 1px solid #962d22 !important;
            box-shadow: 0 2px 5px rgba(0,0,0,0.15) !important;
            min-height: 54px !important;
            width: 100% !important;
        }}
        div[data-testid="stPopover"] button:hover {{
            background: linear-gradient(135deg, #e74c3c, #c0392b) !important;
            color: #ffffff !important;
            border: 1px solid #c0392b !important;
            transform: translateY(-1px);
        }}

        h1, h2, h3, p, label {{
            direction: rtl;
            text-align: right;
        }}
        </style>
        """
    st.markdown(css, unsafe_allow_html=True)
  else:
    st.markdown(
        """
        <style>
        .stApp { background-color: #225c68; }
        [data-testid="stHorizontalBlock"] { gap: 2px !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )


# تطبيق الخلفية
set_bg_hack("logo.png")

# إدارة حالة تسجيل الدخول
if "logged_in" not in st.session_state:
  st.session_state.logged_in = False

# شاشة تسجيل الدخول
if not st.session_state.logged_in:
  st.markdown("<br>", unsafe_allow_html=True)

  col1, col2, col3 = st.columns([1, 1.2, 1])
  with col2:
    st.markdown(
        """
            <div style="text-align: center; margin-bottom: 15px; transform: translateX(-30px);">
                <h2 style="color: #ffffff; font-family: 'Cairo', sans-serif; font-size: 18px; font-weight: bold; text-shadow: 0 2px 4px rgba(0,0,0,0.7); margin-bottom: 4px;">لوحة التحكم المركزية للأنظمة والمنصات</h2>
                <p style="color: #f1c40f; font-size: 15px; font-weight: bold; text-shadow: 0 1px 3px rgba(0,0,0,0.7); margin: 0;">جامعة تيبازة</p>
            </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
      username = st.text_input("اسم المستخدم", placeholder="أدخل اسم المستخدم...")
      password = st.text_input(
          "كلمة المرور", type="password", placeholder="أدخل كلمة المرور..."
      )

      submit = st.form_submit_button("تسجيل الدخول", use_container_width=True)

      if submit:
        if username == "Admin" and password == "biblio/001":
          st.session_state.logged_in = True
          st.rerun()
        else:
          st.error("اسم المستخدم أو كلمة المرور غير صحيحة!")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚪 الخروج", use_container_width=True):
      st.warning("تم إغلاق التطبيق.")

# لوحة التحكم الرئيسية بعد تسجيل الدخول
else:
  pending_count = get_pending_requests_count(SHEET_CSV_URL)

  # الصف العلوي: العنوان + زر طلبات التسجيل الجديدة + زر الإضافة
  col_title, col_req, col_btn = st.columns([5.8, 1.6, 1.3])

  with col_btn:
    with st.popover("➕ إضافة جديد", use_container_width=True):
      st.markdown(
          "<h4 style='text-align: right; color: #c0392b;'>إضافة نظام جديد</h4>",
          unsafe_allow_html=True,
      )
      with st.form("add_system_form_popup"):
        new_name = st.text_input(
            "اسم النظام", placeholder="مثال: منصة الإشعارات"
        )
        new_url = st.text_input(
            "رابط النظام (URL)", placeholder="https://..."
        )
        new_icon = st.text_input("الأيقونة (Emoji)", placeholder="📌")

        submitted = st.form_submit_button("حفظ في القائمة")
        if submitted:
          if new_name and new_url:
            platforms = []
            if os.path.exists("systems.json"):
              with open("systems.json", "r", encoding="utf-8") as f:
                platforms = json.load(f)

            platforms.append({
                "name": new_name,
                "url": new_url,
                "icon": new_icon if new_icon else "🔗",
            })

            with open("systems.json", "w", encoding="utf-8") as f:
              json.dump(platforms, f, ensure_ascii=False, indent=2)

            st.success("تمت الإضافة بنجاح!")
            st.rerun()
          else:
            st.error("الرجاء ملء اسم النظام والرابط!")

  with col_req:
    st.markdown(
        f"""
        <a class="requests-btn" href="{APPSHEET_URL}" target="_blank">
            <span>طلبات التسجيل الجديدة</span>
            <span class="requests-badge">{pending_count}</span>
        </a>
        """,
        unsafe_allow_html=True,
    )

  with col_title:
    st.markdown(
        """
        <div style="background-color: rgba(255, 255, 255, 0.95); padding: 10px 15px; border-radius: 5px; box-shadow: 0 4px 20px rgba(0,0,0,0.2); text-align: center;">
            <h2 style="color: #225c68; margin: 0; font-size: 28px; font-weight: bold; text-align: center;">لوحة التحكم المركزية للأنظمة والمنصات بالمكتبة المركزية - جامعة تيبازة</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

  st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

  # تحميل الأنظمة من ملف systems.json وعرضها في عمودين: أقصى اليمين وأقصى اليسار
  platforms = []
  if os.path.exists("systems.json"):
    with open("systems.json", "r", encoding="utf-8") as f:
      platforms = json.load(f)

  col_right, col_mid, col_left = st.columns([2.2, 5.6, 2.2])
  for index, item in enumerate(platforms):
    title = item.get("name", "")
    icon = item.get("icon", "🔗")
    url = item.get("url", "#")

    if index % 2 == 0:
      target_col = col_right
      side_class = "card-right"
    else:
      target_col = col_left
      side_class = "card-left"

    with target_col:
      st.markdown(
          f"""
                <div class="platform-card {side_class}">
                    <a href="{url}" target="_blank" class="card-content">
                        <span class="card-title">{title}</span>
                        <span class="card-icon">{icon}</span>
                    </a>
                </div>
            """,
          unsafe_allow_html=True,
      )

  st.markdown("<br>", unsafe_allow_html=True)
  if st.button("تسجيل الخروج", type="primary"):
    st.session_state.logged_in = False
    st.rerun()
