var mix = {
    methods: {
        signIn() {
            const username = document.querySelector('#login').value.trim()
            const password = document.querySelector('#password').value

            if (!username || !password) {
                alert('Введите логин и пароль')
                return
            }

            this.postData('/api/sign-in/', {
                username: username,
                password: password,
            })
                .then(() => {
                    location.assign('/')
                })
                .catch((error) => {
                    console.warn('Ошибка авторизации', error.response?.data)
                    alert('Неверный логин или пароль')
                })
        }
    },
    mounted() {},
    data() {
        return {}
    }
}