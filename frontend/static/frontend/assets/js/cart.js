var mix = {
    methods: {
        submitBasket() {
            if (!this.basket || Object.keys(this.basket).length === 0) {
                console.warn('Корзина пустая')
                return
            }

            location.assign('/orders/')
        }
    },
    mounted() {},
    data() {
        return {}
    }
}