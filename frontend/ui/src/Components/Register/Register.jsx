import React, { useState } from "react";
import { register } from "../../utils/auth";
import { useNavigate } from "react-router-dom";
import "./Register.css";
import Swal from "sweetalert2";

const Register = () => {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    fullname: "",
    username: "",
    email: "",
    password: "",
    password2: "",
  });

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (form.password !== form.password2) {
      Swal.fire({
        title: "Error!",
        text: "Passwords do not match!",
        icon: "error",
        confirmButtonText: "OK",
      });
      return;
    }

    const { error } = await register(
      form.fullname,
      form.username, 
      form.email,
      form.password,
      form.password2
    );

    if (error) {
      Swal.fire({
        title: "Registration Failed!",
        text: error,
        icon: "error",   // ✅ fixed (was success before)
        confirmButtonText: "OK",
      });
    } else {
      Swal.fire({
        title: "Success!",
        text: "Registered Successfully!",
        icon: "success",
        confirmButtonText: "OK",
      });
      navigate("/dashboard", { state: { username: form.username } });
    }
  };

  return (
    <div className="register-container">
      <div className="register-box">
        <h2 className="register-title">Create Account</h2>
        <form className="register-form" onSubmit={handleSubmit}>
          <label htmlFor="fullname">Full Name</label>
          <input
            type="text"
            id="fullname"
            name="fullname"
            placeholder="Your full name"
            value={form.fullname}
            onChange={handleChange}
            required
          />

          <label htmlFor="username">User Name</label>
          <input
            type="text"
            id="username"
            name="username"
            placeholder="username"
            value={form.username}
            onChange={handleChange}
            required
          />

          <label htmlFor="email">Email Address</label>
          <input
            type="email"
            id="email"
            name="email"
            placeholder="you@example.com"
            value={form.email}
            onChange={handleChange}
            required
          />

          <label htmlFor="password">Password</label>
          <input
            type="password"
            id="password"
            name="password"
            placeholder="Enter password"
            value={form.password}
            onChange={handleChange}
            required
          />

          <label htmlFor="password2">Confirm Password</label>
          <input
            type="password"
            id="password2"
            name="password2"
            placeholder="Confirm password"
            value={form.password2}
            onChange={handleChange}
            required
          />

          <button type="submit" className="register-btn">
            Register
          </button>
        </form>
        <div className="login-footer">
          <p>
            Already have an account?
            <a href="/login" className="signup-link"> Sign In</a>
          </p>
        </div>
      </div>
      <div className="hero-decorative-1"></div>
      <div className="hero-decorative-2"></div>
    </div>
  );
};

export default Register;
