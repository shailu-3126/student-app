import React, { useEffect, useState } from 'react';
import axios from 'axios';

const API = "http://localhost:5000/students";

function App() {
  const [students, setStudents] = useState([]);
  const [form, setForm] = useState({ name: '', age: '', grade: '' });
  const [editId, setEditId] = useState(null);

  const fetchStudents = async () => {
    const res = await axios.get(API);
    setStudents(res.data);
  };

  useEffect(() => { fetchStudents(); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (editId) {
      await axios.put(`${API}/${editId}`, form);
    } else {
      await axios.post(API, form);
    }
    setForm({ name: '', age: '', grade: '' });
    setEditId(null);
    fetchStudents();
  };

  const handleEdit = (s) => {
    setForm({ name: s.name, age: s.age, grade: s.grade });
    setEditId(s.id);
  };

  const handlePatch = async (id) => {
    await axios.patch(`${API}/${id}`, { grade: 'A+' });
    fetchStudents();
  };

  const handleDelete = async (id) => {
    await axios.delete(`${API}/${id}`);
    fetchStudents();
  };

  return (
    <div style={{ margin: '50px' }}>
      <h2>🎓 Student Manager</h2>
      <form onSubmit={handleSubmit}>
        <input placeholder="Name" value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} />
        <input placeholder="Age" value={form.age} onChange={e => setForm({ ...form, age: e.target.value })} />
        <input placeholder="Grade" value={form.grade} onChange={e => setForm({ ...form, grade: e.target.value })} />
        <button type="submit">{editId ? "Update" : "Add"}</button>
      </form>

      <ul>
        {students.map(s => (
          <li key={s.id}>
            {s.name} ({s.age} yrs) - {s.grade}
            <button onClick={() => handleEdit(s)}>✏️</button>
            <button onClick={() => handlePatch(s.id)}>🔁</button>
            <button onClick={() => handleDelete(s.id)}>❌</button>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default App;
