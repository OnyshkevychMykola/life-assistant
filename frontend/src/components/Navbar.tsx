import { NavLink } from "react-router-dom";

export function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbarBrand">
        <span className="navbarLogo">&#129504;</span>
        <span className="navbarTitle">Life Assistant</span>
      </div>
      <div className="navbarLinks">
        <NavLink to="/" end className={({ isActive }) => isActive ? "navLink navLinkActive" : "navLink"}>
          Запитати
        </NavLink>
        <NavLink to="/add" className={({ isActive }) => isActive ? "navLink navLinkActive" : "navLink"}>
          Додати ситуацію
        </NavLink>
        <NavLink to="/history" className={({ isActive }) => isActive ? "navLink navLinkActive" : "navLink"}>
          Історія
        </NavLink>
        <NavLink to="/profile" className={({ isActive }) => isActive ? "navLink navLinkActive" : "navLink"}>
          Профіль
        </NavLink>
      </div>
      <style>{`
        .navbar {
          display: flex;
          align-items: center;
          justify-content: space-between;
          padding: 14px 32px;
          background: var(--color-surface);
          border-bottom: 1px solid var(--color-border);
          position: sticky;
          top: 0;
          z-index: 100;
        }
        .navbarBrand { display: flex; align-items: center; gap: 10px; }
        .navbarLogo { font-size: 22px; }
        .navbarTitle { font-weight: 700; font-size: 17px; color: var(--color-text); }
        .navbarLinks { display: flex; gap: 8px; }
        .navLink {
          padding: 7px 16px;
          border-radius: var(--radius-sm);
          color: var(--color-text-muted);
          font-size: 14px;
          font-weight: 500;
          transition: color 0.15s, background 0.15s;
        }
        .navLink:hover { color: var(--color-text); background: var(--color-surface-raised); }
        .navLinkActive { color: var(--color-primary) !important; background: rgba(108,142,247,0.12) !important; }
      `}</style>
    </nav>
  );
}
