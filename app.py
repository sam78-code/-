import streamlit as st
from supabase import create_client

# ----------------------------
# Page Setup
# ----------------------------
st.set_page_config(page_title="EduFund Portal", layout="centered")

# ----------------------------
# Supabase
# ----------------------------
supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)

# ----------------------------
# CSS
# ----------------------------
st.markdown("""
<style>
.small-title {
    font-size:1.5rem !important;
    color:#10b981 !important;
    font-weight:800;
}

.text-green{
    color:#10b981 !important;
    font-weight:bold;
}

.table-container{
    overflow-x:auto;
    border-radius:12px;
    border:1px solid var(--border-color);
}

table{
    width:100%;
    border-collapse:collapse;
    background-color:var(--secondary-background-color);
}

th{
    padding:12px;
    text-align:left;
    border-bottom:2px solid #10b981;
    color:#10b981;
}

td{
    padding:12px;
    border-bottom:1px solid var(--border-color);
}
</style>
""", unsafe_allow_html=True)

# ----------------------------
# Database Functions
# ----------------------------
def load_data():
    response = (
        supabase
        .table("donations")
        .select("*")
        .order("id", desc=True)
        .execute()
    )
    return response.data

def add_donation(name, amount, method):
    supabase.table("donations").insert({
        "name": name,
        "amount": amount,
        "method": method
    }).execute()

def delete_donation(donation_id):
    supabase.table("donations").delete().eq(
        "id",
        donation_id
    ).execute()

# ----------------------------
# Session State
# ----------------------------
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

donations = load_data()

# ----------------------------
# Header
# ----------------------------
st.markdown(
    '<p class="small-title">၂၀၂၅-၂၀၂၆ ပညာသင်နှစ် ရွှေဝတီကျောင်းသား/သူဟောင်းများ၏ ဆရာကန်တော့ပွဲ</p>',
    unsafe_allow_html=True
)

st.markdown("ဆရာကန်တော့ပွဲ အလှူငွေစာရင်း")

total_amount = sum(d["amount"] for d in donations)

st.markdown(
    f"### <span class='text-green'>စုစုပေါင်း ရရှိငွေ: {total_amount:,} MMK</span>",
    unsafe_allow_html=True
)

st.write("")

# ----------------------------
# Admin
# ----------------------------
with st.expander("⚙️ အက်ဒမင် စီမံခန့်ခွဲမှု"):

    if not st.session_state.authenticated:

        password = st.text_input(
            "စကားဝှက်",
            type="password"
        )

        if st.button("ဝင်မည်"):

            if password == st.secrets["ADMIN_PASSWORD"]:
                st.session_state.authenticated = True
                st.rerun()

            else:
                st.error("စကားဝှက် မှားယွင်းနေပါသည်။")

    else:

        if st.button("Logout"):
            st.session_state.authenticated = False
            st.rerun()

        st.subheader("အလှူငွေ ထည့်မည်")

        with st.form("add_form", clear_on_submit=True):

            name = st.text_input("အလှူရှင်အမည်")

            amount = st.number_input(
                "ပမာဏ (MMK)",
                min_value=1,
                step=1000
            )

            method = st.selectbox(
                "ငွေပေးချေမှု",
                ["KBZ Pay", "Wave Pay"]
            )

            if st.form_submit_button("အတည်ပြုမည်"):

                add_donation(
                    name,
                    amount,
                    method
                )

                st.success("အောင်မြင်ပါသည်။")
                st.rerun()

# ----------------------------
# Donation Table
# ----------------------------
st.subheader("အလှူငွေ စာရင်း")

if len(donations) == 0:

    st.info("လက်ရှိတွင် အလှူငွေ မရှိသေးပါ။")

else:

    table_html = f"""
    <div class="table-container">
        <table>
            <thead>
                <tr>
                    <th>အမည်</th>
                    <th>နည်းလမ်း</th>
                    <th>ပမာဏ (MMK)</th>
                </tr>
            </thead>
            <tbody>
                {''.join([
                    f"<tr><td>{d['name']}</td><td>{d['method']}</td><td>{d['amount']:,}</td></tr>"
                    for d in donations
                ])}
            </tbody>
        </table>
    </div>
    """

    st.markdown(table_html, unsafe_allow_html=True)

# ----------------------------
# Delete
# ----------------------------
if st.session_state.authenticated and len(donations) > 0:

    st.divider()

    st.write("🗑️ အလှူငွေ ဖျက်ရန်")

    for d in donations:

        if st.button(
            f"ဖျက်မည်: {d['name']} ({d['amount']:,})",
            key=d["id"]
        ):

            delete_donation(d["id"])

            st.success("ဖျက်ပြီးပါပြီ။")

            st.rerun()