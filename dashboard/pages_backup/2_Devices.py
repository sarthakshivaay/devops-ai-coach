import streamlit as st

from auth.decorators import roles_required, get_current_user, login_required
from utils.device_manager import list_devices, create_device, update_device, delete_device


st.set_page_config(page_title="Devices - DevOps AI Coach", page_icon="🖥️", layout="wide")


def render_device_form(mode: str, initial: dict = None):
    if initial is None:
        initial = {}

    device_name = st.text_input("Device Name", value=initial.get("device_name", ""))
    hostname = st.text_input("Hostname", value=initial.get("hostname", ""))
    ip_address = st.text_input("IP Address", value=initial.get("ip_address", ""))
    device_type = st.selectbox(
        "Device Type",
        options=["Laptop", "Desktop", "Server", "VM", "Container", "Other"],
        index=0 if not initial.get("device_type") else 5,
    )
    platform = st.selectbox(
        "Platform",
        options=["macOS", "Linux", "Windows", "Other"],
        index=0,
    )
    status = st.selectbox(
        "Status",
        options=["online", "offline", "error"],
        index=1,
    )
    is_active = st.checkbox("Active", value=initial.get("is_active", True))
    tags = st.text_input("Tags (comma-separated)", value=initial.get("tags", ""))

    submitted = st.button("Save", type="primary")
    if submitted:
        data = {
            "device_name": device_name.strip(),
            "hostname": hostname.strip() or None,
            "ip_address": ip_address.strip() or None,
            "device_type": device_type,
            "platform": platform,
            "status": status,
            "is_active": is_active,
            "tags": tags.strip(),
        }
        if not data["device_name"]:
            st.error("Device name is required.")
            return None

        return data

    return None


def main():
    login_required()
    user = get_current_user()
    st.title("🖥️ Devices")

    col_left, col_right = st.columns([2, 1])

    with col_left:
        st.subheader("Registered Devices")

        devices = list_devices()
        if not devices:
            st.info("No devices registered yet. Add your first device using the form on the right.")
        else:
            st.dataframe(
                [
                    {
                        "ID": d["device_id"],
                        "Name": d["device_name"],
                        "Hostname": d["hostname"],
                        "IP": d["ip_address"],
                        "Type": d["device_type"],
                        "Platform": d["platform"],
                        "Status": d["status"],
                        "Active": d["is_active"],
                        "Tags": d["tags"],
                    }
                    for d in devices
                ],
                use_container_width=True,
            )

    with col_right:
        st.subheader("Add / Edit Device")

        if user["role"] not in ("admin", "operator"):
            st.info("Only admins and operators can manage devices.")
            return

        mode = st.radio("Mode", ["Add new", "Edit existing", "Delete"], horizontal=True)

        if mode == "Add new":
            data = render_device_form("add")
            if data:
                device_id = create_device(data)
                st.success(f"Device created with ID {device_id}")
                st.rerun()

        elif mode == "Edit existing":
            devices = list_devices()
            if not devices:
                st.info("No devices to edit.")
                return
            id_to_label = {d["device_id"]: f"{d['device_id']} - {d['device_name']}" for d in devices}
            selected_id = st.selectbox(
                "Select device",
                options=list(id_to_label.keys()),
                format_func=lambda x: id_to_label[x],
            )
            current = next(d for d in devices if d["device_id"] == selected_id)

            data = render_device_form("edit", initial=current)
            if data:
                update_device(selected_id, data)
                st.success("Device updated.")
                st.rerun()

        elif mode == "Delete":
            devices = list_devices()
            if not devices:
                st.info("No devices to delete.")
                return
            id_to_label = {d["device_id"]: f"{d['device_id']} - {d['device_name']}" for d in devices}
            selected_id = st.selectbox(
                "Select device to delete",
                options=list(id_to_label.keys()),
                format_func=lambda x: id_to_label[x],
            )
            confirm = st.checkbox("Yes, I really want to delete this device.")
            if st.button("Delete", type="primary", disabled=not confirm):
                delete_device(selected_id)
                st.success("Device deleted.")
                st.rerun()


if __name__ == "__main__":
    main()
