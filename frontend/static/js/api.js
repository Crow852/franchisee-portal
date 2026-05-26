/**
 * Cliente HTTP para a API do Portal Licenciadas CPE.
 * Injeta o token JWT automaticamente em todas as requisições autenticadas.
 */

const api = {
  _token() {
    return localStorage.getItem('token');
  },

  _headers(comCorpo = false) {
    const h = { Authorization: `Bearer ${this._token()}` };
    if (comCorpo) h['Content-Type'] = 'application/json';
    return h;
  },

  async _tratar(resp) {
    if (resp.status === 401) {
      // Token expirado ou inválido — redireciona para login
      localStorage.removeItem('token');
      localStorage.removeItem('usuario');
      window.location.href = '/';
      throw new Error('Sessão expirada');
    }
    if (!resp.ok) {
      const corpo = await resp.json().catch(() => ({}));
      throw new Error(corpo.detail || `Erro ${resp.status}`);
    }
    return resp.json();
  },

  async get(url) {
    const resp = await fetch(url, { headers: this._headers() });
    return this._tratar(resp);
  },

  async post(url, dados) {
    const resp = await fetch(url, {
      method: 'POST',
      headers: this._headers(true),
      body: JSON.stringify(dados),
    });
    return this._tratar(resp);
  },

  async put(url, dados) {
    const resp = await fetch(url, {
      method: 'PUT',
      headers: this._headers(true),
      body: JSON.stringify(dados),
    });
    return this._tratar(resp);
  },

  async delete(url) {
    const resp = await fetch(url, {
      method: 'DELETE',
      headers: this._headers(),
    });
    return this._tratar(resp);
  },
};

/**
 * Verifica se há um usuário autenticado com a role esperada.
 * Redireciona para login caso contrário.
 *
 * @param {string} roleEsperada - "admin" ou "licenciada"
 * @returns {object} dados do usuário armazenados no localStorage
 */
function verificarAuth(roleEsperada) {
  const token = localStorage.getItem('token');
  const usuarioRaw = localStorage.getItem('usuario');

  if (!token || !usuarioRaw) {
    window.location.href = '/';
    throw new Error('Não autenticado');
  }

  const usuario = JSON.parse(usuarioRaw);

  if (roleEsperada && usuario.role !== roleEsperada) {
    // Role incorreta — redireciona para a área correta
    window.location.href = usuario.role === 'admin' ? '/admin' : '/portal';
    throw new Error('Role incorreta');
  }

  return usuario;
}
