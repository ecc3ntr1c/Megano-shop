var mix = {
    methods: {
        getOrder(orderId) {
            if (!Number.isFinite(orderId)) return

            this.getData(`/api/order/${orderId}/`)
                .then(data => {
                    this.orderId = data.id
                    this.createdAt = data.createdAt
                    this.fullName = data.fullName
                    this.phone = data.phone
                    this.email = data.email
                    this.deliveryType = data.deliveryType
                    this.city = data.city
                    this.address = data.address
                    this.paymentType = data.paymentType
                    this.status = data.status
                    this.paymentStatus = data.paymentStatus
                    this.totalCost = data.totalCost
                    this.products = data.products

                    if (typeof data.paymentError !== 'undefined') {
                        this.paymentError = data.paymentError
                    }
                })
                .catch(() => {
                    console.warn('Ошибка получения заказа')
                })
        },

        loadBasketForOrder() {
            this.getData('/api/basket/')
                .then(data => {
                    this.products = data

                    if (!data.length) {
                        console.warn('Корзина пустая')
                        location.assign('/cart/')
                    }
                })
                .catch(() => {
                    console.warn('Ошибка получения корзины для оформления заказа')
                    this.products = []
                })
        },

        isValidEmail(value) {
            return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(value || '').trim())
        },

        validateContactStep() {
            this.errors.fullName = ''
            this.errors.phone = ''
            this.errors.email = ''

            let isValid = true

            if (!this.fullName || !this.fullName.trim()) {
                this.errors.fullName = 'Введите ФИО'
                isValid = false
            }

            if (!this.phone || !this.phone.trim()) {
                this.errors.phone = 'Введите телефон'
                isValid = false
            }

            if (!this.email || !this.email.trim()) {
                this.errors.email = 'Введите email'
                isValid = false
            } else if (!this.isValidEmail(this.email)) {
                this.errors.email = 'Введите корректный email'
                isValid = false
            }

            return isValid
        },

        validateDeliveryStep() {
            this.errors.deliveryType = ''
            this.errors.city = ''
            this.errors.address = ''

            let isValid = true

            if (!this.deliveryType) {
                this.errors.deliveryType = 'Выберите способ доставки'
                isValid = false
            }

            if (!this.city || !this.city.trim()) {
                this.errors.city = 'Введите город'
                isValid = false
            }

            if (!this.address || !this.address.trim()) {
                this.errors.address = 'Введите адрес'
                isValid = false
            }

            return isValid
        },

        validatePaymentStep() {
            this.errors.paymentType = ''

            if (!this.paymentType) {
                this.errors.paymentType = 'Выберите способ оплаты'
                return false
            }

            return true
        },

        validateOrderForm() {
            const contactIsValid = this.validateContactStep()
            const deliveryIsValid = this.validateDeliveryStep()
            const paymentIsValid = this.validatePaymentStep()

            return contactIsValid && deliveryIsValid && paymentIsValid
        },

        goToStep(stepNumber) {
            document.querySelectorAll('.Order-block').forEach(block => {
                block.classList.remove('Order-block_OPEN')
            })

            const targetBlock = document.querySelector(`#step${stepNumber}`)

            if (targetBlock) {
                targetBlock.classList.add('Order-block_OPEN')
            }

            document.querySelectorAll('.Order-navigate .menu-item').forEach((item, index) => {
                item.classList.toggle('menu-item_ACTIVE', index === stepNumber - 1)
            })

            location.hash = `step${stepNumber}`
        },

        goToStepIfValid(stepNumber) {
            if (stepNumber >= 2 && !this.validateContactStep()) {
                this.goToStep(1)
                return
            }

            if (stepNumber >= 3 && !this.validateDeliveryStep()) {
                this.goToStep(2)
                return
            }

            if (stepNumber >= 4 && !this.validatePaymentStep()) {
                this.goToStep(3)
                return
            }

            this.goToStep(stepNumber)
        },

        getDeliveryTypeTitle(value) {
            const titles = {
                ordinary: 'Обычная доставка',
                express: 'Экспресс-доставка',
            }

            return titles[value] || value
        },

        getPaymentTypeTitle(value) {
            const titles = {
                online: 'Онлайн картой',
                someone: 'Онлайн со случайного чужого счёта',
            }

            return titles[value] || value
        },

        getPaymentUrl() {
            if (!this.orderId) {
                return '#'
            }

            if (this.paymentType === 'someone') {
                return `/payment-someone/${this.orderId}/`
            }

            return `/payment/${this.orderId}/`
        },

        confirmOrder() {
            if (!this.validateOrderForm()) {
                console.warn('Форма заказа заполнена некорректно', this.errors)
                return
            }

            const payload = {
                fullName: this.fullName,
                phone: this.phone,
                email: this.email,
                deliveryType: this.deliveryType,
                paymentType: this.paymentType,
                city: this.city,
                address: this.address,
            }

            this.postData('/api/orders/', payload)
                .then(({data}) => {
                    const orderId = data.orderId || data.id

                    if (!orderId) {
                        console.warn('Backend не вернул id созданного заказа')
                        return
                    }

                    location.replace(`/orders/${orderId}/`)
                })
                .catch((error) => {
                    console.warn('Ошибка при создании заказа', error.response?.data)
                })
        },

        loadProfileForOrder() {
            this.getData('/api/profile/')
                .then(data => {
                    if (!this.fullName) {
                        this.fullName = data.fullName || ''
                    }

                    if (!this.phone) {
                        this.phone = data.phone || ''
                    }

                    if (!this.email) {
                        this.email = data.email || ''
                    }
                })
                .catch(() => {
                    console.warn('Ошибка получения профиля пользователя')
                })
        },

        auth() {
            const username = document.querySelector('#username').value
            const password = document.querySelector('#password').value

            this.postData('/api/sign-in/', {username, password})
                .then(() => {
                    location.assign('/orders/')
                })
                .catch((error) => {
                    console.warn('Ошибка авторизации', error.response?.data)
                    alert('Ошибка авторизации')
                })
        }
    },

    mounted() {
        const parts = location.pathname.split('/').filter(Boolean)

        if (parts[0] === 'orders' && parts.length === 1) {
            this.orderId = null
            this.loadBasketForOrder()
            this.loadProfileForOrder()
            return
        }

        if ((parts[0] === 'orders' || parts[0] === 'order-detail') && parts[1]) {
            const orderId = Number(parts[1])

            if (Number.isFinite(orderId)) {
                this.orderId = orderId
                this.getOrder(orderId)
            }
        }
    },

    data() {
        return {
            orderId: null,
            createdAt: null,

            fullName: '',
            phone: '',
            email: '',
            deliveryType: 'ordinary',
            city: '',
            address: '',
            paymentType: 'online',

            status: null,
            paymentStatus: null,
            totalCost: null,
            products: [],
            paymentError: null,

            errors: {
                fullName: '',
                phone: '',
                email: '',
                city: '',
                address: '',
                deliveryType: '',
                paymentType: '',
            },
        }
    },
}