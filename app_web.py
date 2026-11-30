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


# دالة لتضمين الشعار كخلفية بوضوح عالٍ وتنسيق العناصر
def set_bg_hack(image_file):
  bg_layer = ""
  if os.path.exists(image_file):
    with open(image_file, "rb") as f:
      encoded = base64.b64encode(f.read()).decode()
    bg_layer = (
        f'background-image: linear-gradient(rgba(34, 92, 104, 0.45), rgba(34, 92, 104, 0.45)), '
        f'url("data:image/png;base64,{encoded}");'
        f'background-size: 55% auto;'
        f'background-repeat: no-repeat;'
        f'background-position: center;'
        f'background-attachment: fixed;'
    )

  st.markdown(
      f"""
        <style>
        .stApp {{
            background-color: #225c68;
            {bg_layer}
        }}

        /* تقليص المساحة العلوية فوق العنوان */
        header[data-testid="stHeader"] {{
            background: transparent !important;
            height: 2rem !important;
        }}
        .block-container {{
            padding-top: 0.4rem !important;
            padding-bottom: 1.5rem !important;
        }}

        [data-testid="stHorizontalBlock"] {{
            gap: 4px !important;
        }}

        [data-testid="column"] {{
            min-width: 0 !important;
            padding: 0 2px !important;
        }}

        /* إطار تسجيل الدخول */
        .stForm {{
            background-color: rgba(255, 255, 255, 0.95);
            padding: 25px !important;
            border-radius: 15px !important;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            max-width: 380px !important;
            margin: 0 auto !important;
        }}

        /* إطار العنوان الممتد من بداية العمود الأيمن إلى نهاية العمود الأيسر */
        .header-banner {{
            background-color: #009668;
            padding: 12px 20px;
            border-radius: 8px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.22);
            border: 1px solid rgba(255, 255, 255, 0.18);
            width: 100%;
            text-align: center;
        }}
        .header-banner h2 {{
            color: #ffffff !important;
            margin: 0 !important;
            font-size: 26px !important;
            font-weight: 800 !important;
            text-align: center !important;
            line-height: 1.3;
        }}

        /* بطاقات المنصات: 75mm عرض × 18mm ارتفاع باللون الأبيض */
        .platform-card {{
            background-color: #ffffff !important;
            padding: 3px 10px;
            border-radius: 8px;
            box-shadow: 0 3px 8px rgba(0,0,0,0.18);
            width: 75mm !important;
            height: 18mm !important;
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

        .card-right {{
            margin-left: auto !important;
            margin-right: 0 !important;
        }}
        .card-left {{
            margin-left: 0 !important;
            margin-right: auto !important;
        }}

        .card-content {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            width: 100%;
            height: 100%;
            text-decoration: none !important;
        }}
        .card-icon {{
            font-size: 20px;
            margin-right: 8px;
            flex-shrink: 0;
            line-height: 1;
        }}
        .card-title {{
            font-weight: bold;
            font-size: 17px;
            color: #111111 !important;
            text-align: right;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            flex: 1;
            line-height: 1.25;
        }}

        /* زر إضافة جديد (Popover) أسفل العمود الأوسط: 75mm عرض × 18mm ارتفاع */
        div[data-testid="stPopover"] {{
            width: 75mm !important;
            margin-left: auto !important;
            margin-right: auto !important;
            margin-top: 12px;
            margin-bottom: 8px;
        }}
        div[data-testid="stPopover"] > div,
        div[data-testid="stPopover"] button {{
            background: linear-gradient(135deg, #c0392b, #962d22) !important;
            color: #ffffff !important;
            font-weight: bold !important;
            font-size: 17px !important;
            border-radius: 8px !important;
            border: 1px solid #962d22 !important;
            box-shadow: 0 3px 8px rgba(0,0,0,0.2) !important;
            width: 75mm !important;
            min-width: 75mm !important;
            max-width: 75mm !important;
            height: 18mm !important;
            min-height: 18mm !important;
            padding: 3px 10px !important;
        }}
        div[data-testid="stPopover"] button:hover {{
            background: linear-gradient(135deg, #e74c3c, #c0392b) !important;
            color: #ffffff !important;
            transform: translateY(-1px);
        }}

        /* زر طلبات التسجيل الجديدة أسفل العمود الأيسر: 75mm عرض × 18mm ارتفاع */
        .requests-btn {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
            background-color: #ffffff;
            color: #111111 !important;
            text-decoration: none !important;
            font-weight: bold;
            font-size: 16.5px;
            padding: 3px 10px;
            border-radius: 8px;
            border: 1px solid rgba(0,0,0,0.15);
            box-shadow: 0 3px 8px rgba(0,0,0,0.18);
            transition: transform 0.2s ease, background-color 0.2s ease;
            width: 75mm !important;
            height: 18mm !important;
            margin-left: 0 !important;
            margin-right: auto !important;
            margin-bottom: 8px;
        }}
        .requests-btn:hover {{
            background-color: #f8f9fa;
            transform: translateY(-1px);
        }}
        .requests-badge {{
            background-color: #c0392b;
            color: #ffffff;
            padding: 2px 9px;
            border-radius: 12px;
            font-size: 14px;
            font-weight: 800;
            flex-shrink: 0;
        }}

        h1, h2, h3, p, label {{
            direction: rtl;
            text-align: right;
        }}
        </style>
        """,
      unsafe_allow_html=True,
  )


set_bg_hack("logo.png")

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

  # إطار العنوان الممتد من بداية العمود الأيمن إلى نهاية العمود الأيسر باللون الأخضر
  st.markdown(
      """
      <div class="header-banner">
          <h2>لوحة التحكم المركزية للأنظمة والمنصات بالمكتبة المركزية - جامعة تيبازة</h2>
      </div>
      """,
      unsafe_allow_html=True,
  )

  st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)

  # تحميل الأنظمة وتوزيعها على العمودين الأيمن والأيسر
  platforms = []
  if os.path.exists("systems.json"):
    with open("systems.json", "r", encoding="utf-8") as f:
      platforms = json.load(f)

  right_items = [item for idx, item in enumerate(platforms) if idx % 2 == 0]
  left_items = [item for idx, item in enumerate(platforms) if idx % 2 != 0]

  col_right, col_mid, col_left = st.columns([2.2, 5.6, 2.2])

  # العمود الأيمن: البطاقات فقط
  with col_right:
    for item in right_items:
      title = item.get("name", "")
      icon = item.get("icon", "🔗")
      url = item.get("url", "#")
      st.markdown(
          f"""
          <div class="platform-card card-right">
              <a href="{url}" target="_blank" class="card-content">
                  <span class="card-title">{title}</span>
                  <span class="card-icon">{icon}</span>
              </a>
          </div>
          """,
          unsafe_allow_html=True,
      )

  # العمود الأوسط: زر «إضافة جديد» في الأسفل
  with col_mid:
    st.markdown("<div style='height: 360px;'></div>", unsafe_allow_html=True)
    with st.popover("➕ إضافة جديد", use_container_width=False):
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
            updated = []
            if os.path.exists("systems.json"):
              with open("systems.json", "r", encoding="utf-8") as f:
                updated = json.load(f)
            updated.append({
                "name": new_name,
                "url": new_url,
                "icon": new_icon if new_icon else "🔗",
            })
            with open("systems.json", "w", encoding="utf-8") as f:
              json.dump(updated, f, ensure_ascii=False, indent=2)
            st.success("تمت الإضافة بنجاح!")
            st.rerun()
          else:
            st.error("الرجاء ملء اسم النظام والرابط!")

  # العمود الأيسر: البطاقات ثم زر «طلبات التسجيل الجديدة» في الأسفل
  with col_left:
    for item in left_items:
      title = item.get("name", "")
      icon = item.get("icon", "🔗")
      url = item.get("url", "#")
      st.markdown(
          f"""
          <div class="platform-card card-left">
              <a href="{url}" target="_blank" class="card-content">
                  <span class="card-title">{title}</span>
                  <span class="card-icon">{icon}</span>
              </a>
          </div>
          """,
          unsafe_allow_html=True,
      )

    st.markdown(
        f"""
        <a class="requests-btn" href="{APPSHEET_URL}" target="_blank">
            <span>طلبات التسجيل الجديدة</span>
            <span class="requests-badge">{pending_count}</span>
        </a>
        """,
        unsafe_allow_html=True,
    )

  st.markdown("<br>", unsafe_allow_html=True)
  if st.button("تسجيل الخروج", type="primary"):
    st.session_state.logged_in = False
    st.rerun()
