export type UserLoginType = {
  telephone: string
  password: string
  method: string
  platform?: string
  login_role?: 'admin' | 'user'
}

export type UserType = {
  telephone: string
  nickname: string
  id: number
  avatar: string
  name: string
}
