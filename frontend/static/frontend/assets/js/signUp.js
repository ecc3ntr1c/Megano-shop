var mix = {
    methods: {
        signUp() {
            const name = document.querySelector('#name').value.trim()
            const username = document.querySelector('#login').value.trim()
            const password = document.querySelector('#password').value

            if (!name || !username || !password) {
                alert('Заполните имя, логин и пароль')
                return
            }

            this.postData('/api/sign-up/', {
                name: name,
                username: username,
                password: password,
            })
                .then(() => {
                    location.assign('/')
                })
                .catch((error) => {
                    console.warn('Ошибка регистрации', error.response?.data)

                    const data = error.response?.data

                    if (data?.username) {
                        alert(`Ошибка логина: ${data.username}`)
                    } else if (data?.password) {
                        alert(`Ошибка пароля: ${data.password}`)
                    } else if (data?.name) {
                        alert(`Ошибка имени: ${data.name}`)
                    } else {
                        alert('Ошибка регистрации')
                    }
                })
        }
    },
    mounted() {},
    data() {
        return {}
    }
}