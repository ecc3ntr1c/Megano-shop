var mix = {
    methods: {
        getUserAccount() {
            this.getData("/api/account/")
                .then(data => {
                    this.fullName = data.fullName
                    this.avatar = data.avatar
                    this.lastOrder = data.lastOrder
                })
                .catch((error) => {
                    console.warn('Ошибка при получении данных личного кабинета', error)

                    if (error.response?.status === 401 || error.response?.status === 403) {
                        location.assign('/sign-in/')
                    }
                })
        },
    },
    mounted() {
        this.getUserAccount();
    },
    data() {
        return {
            fullName: "",
            avatar: {
                src: "/static/frontend/assets/img/icons/user_icon.svg",
                alt: "Аватар",
            },
            lastOrder: null,
        }
    },
}