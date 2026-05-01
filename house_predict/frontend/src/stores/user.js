import { reactive } from 'vue'

const TOKEN_KEY = 'house_predict_token'

export const userStore = reactive({
  token: localStorage.getItem(TOKEN_KEY) || '',
  user: null,

  get isLoggedIn() {
    return !!this.token
  },

  get isAdmin() {
    return this.user?.role === 'admin'
  },

  setUser(user) {
    this.user = user
  },

  setToken(token) {
    this.token = token
    localStorage.setItem(TOKEN_KEY, token)
  },

  logout() {
    this.token = ''
    this.user = null
    localStorage.removeItem(TOKEN_KEY)
  }
})
