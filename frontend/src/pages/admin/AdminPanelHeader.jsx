import { useEffect, useRef, useState } from "react";
import UserMenu from "../../components/UserMenu";

export default function AdminPanelHeader({ title, children }) {
  const [isUserMenuOpen, setIsUserMenuOpen] = useState(false);
  const userMenuRef = useRef(null);

  useEffect(() => {
    if (!isUserMenuOpen) return undefined;

    function closeOnOutsideClick(event) {
      if (!userMenuRef.current?.contains(event.target)) {
        setIsUserMenuOpen(false);
      }
    }

    function closeOnEscape(event) {
      if (event.key === "Escape") setIsUserMenuOpen(false);
    }

    document.addEventListener("mousedown", closeOnOutsideClick);
    document.addEventListener("keydown", closeOnEscape);
    return () => {
      document.removeEventListener("mousedown", closeOnOutsideClick);
      document.removeEventListener("keydown", closeOnEscape);
    };
  }, [isUserMenuOpen]);

  return (
    <div className="ad-tieu-de">
      <h2>{title}</h2>
      <div className="ad-panel-heading-actions">
        {children}
        <div className="ad-user-menu" ref={userMenuRef}>
          <button
            type="button"
            className="ad-user-trigger"
            onClick={() => setIsUserMenuOpen((isOpen) => !isOpen)}
            aria-label="Mở menu tài khoản"
            aria-expanded={isUserMenuOpen}
            aria-haspopup="menu"
            title="Tài khoản"
          >
            <i className="fa-solid fa-circle-user" aria-hidden="true"></i>
            <i className="fa-solid fa-chevron-down ad-user-chevron" aria-hidden="true"></i>
          </button>
          {isUserMenuOpen && (
            <UserMenu onClose={() => setIsUserMenuOpen(false)} />
          )}
        </div>
      </div>
    </div>
  );
}
