import { redirect } from "next/navigation";
import { type AuthUser } from "@/lib/api";
import { serverApi, getServerToken } from "@/lib/server-api";
import { setUserRole } from "../actions";

type AdminUser = {
  id: number | string;
  email: string;
  role: string;
};

export default async function AdminUsersPage() {
  const token = await getServerToken();
  if (!token) redirect("/login");
  const me = await serverApi<AuthUser>("/api/auth/me", { token });
  if (me.role !== "admin") redirect("/");

  let users: AdminUser[] = [];
  try {
    users = await serverApi<AdminUser[]>("/api/admin/users", { token });
  } catch {
    users = [];
  }

  return (
    <div>
      <h1>Users</h1>
      {users.length === 0 ? (
        <p>No users.</p>
      ) : (
        <table className="list">
          <thead>
            <tr>
              <th>ID</th>
              <th>Email</th>
              <th>Role</th>
              <th>Set role</th>
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>{String(u.id)}</td>
                <td>{u.email}</td>
                <td>{u.role}</td>
                <td>
                  <form
                    action={async (formData: FormData) => {
                      const role = String(formData.get("role"));
                      await setUserRole(u.id, role);
                    }}
                  >
                    <input type="hidden" name="userId" value={String(u.id)} />
                    <select name="role" defaultValue={u.role}>
                      <option value="customer">customer</option>
                      <option value="admin">admin</option>
                    </select>
                    <button type="submit">Save</button>
                  </form>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
