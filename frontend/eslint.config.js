import vue from 'eslint-plugin-vue'
export default [{ignores:['src/generated.js']},...vue.configs['flat/essential'],{rules:{'vue/no-v-html':'error','no-unused-vars':'error'}}]
