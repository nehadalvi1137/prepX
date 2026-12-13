import { useState } from "react";
import "./PasswordField.css";

function PasswordField({ value, onChange, placeholder }) {
  const [show, setShow] = useState(false);

  return (
    <div className="pw-field">
      <input
        type={show ? "text" : "password"}
        placeholder={placeholder || "Password"}
        value={value}
        onChange={onChange}
      />
      <button
        type="button"
        className="pw-toggle"
        onClick={() => setShow(!show)}
        title={show ? "Hide password" : "Show password"}
      >
        {show ? "🙈 Hide" : "👁 Show"}
      </button>
    </div>
  );
}

export default PasswordField;