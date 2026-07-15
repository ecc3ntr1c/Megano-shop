var mix = {
    methods: {
        formatAccountNumber() {
            const digits = String(this.number || '')
                .replace(/\D/g, '')
                .slice(0, 16)

            this.number = digits
                .replace(/(.{4})/g, '$1 ')
                .trim()
        },

        getOrderId() {
            const parts = location.pathname.split('/').filter(Boolean)

            if (parts[0] === 'payment-someone' && parts[1]) {
                const orderId = Number(parts[1])

                if (Number.isFinite(orderId)) {
                    return orderId
                }
            }

            return null
        },

        generateAccountNumber() {
            let digits = ''

            for (let i = 0; i < 15; i++) {
                digits += String(Math.floor(Math.random() * 10))
            }

            const evenDigits = ['0', '2', '4', '6', '8']
            digits += evenDigits[Math.floor(Math.random() * evenDigits.length)]

            this.number = digits
                .replace(/(.{4})/g, '$1 ')
                .trim()
        },

        submitSomeonePayment() {
            const orderId = this.getOrderId()

            if (!orderId) {
                console.warn('Не удалось определить id заказа для оплаты')
                alert('Не удалось определить заказ для оплаты')
                return
            }

            const cleanNumber = String(this.number || '').replace(/\D/g, '')

            if (cleanNumber.length !== 16) {
                alert('Номер счёта должен содержать 16 цифр')
                return
            }

            const payload = {
                number: cleanNumber,
            }

            console.log('PAYMENT SOMEONE PAYLOAD:', payload)

            this.postData(`/api/payment/${orderId}/`, payload)
                .then(() => {
                    alert('Успешная оплата')
                    location.assign(`/orders/${orderId}/`)
                })
                .catch((error) => {
                    console.warn('Ошибка при оплате с чужого счёта', error.response?.data)
                    location.assign(`/orders/${orderId}/`)
                })
        }
    },

    data() {
        return {
            number: '',
        }
    }
}