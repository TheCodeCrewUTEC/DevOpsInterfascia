<#import "template.ftl" as layout>
<#import "register-commons.ftl" as registerCommons>
<#import "perfil-campos.ftl" as perfil>
<#assign attrs = perfil.attrs>

<#macro passwordField name labelKey autocomplete="new-password">
    <div class="ifx-field ifx-field--compact">
        <label for="${name}">${msg(labelKey)}*</label>
        <input id="${name}" name="${name}" type="password" autocomplete="${autocomplete}" required
               <#if name == "password">aria-describedby="password-reglas"</#if>
               aria-invalid="<#if messagesPerField.existsError(name)>true</#if>" />
        <#if name == "password">
            <#-- Misma política que el realm (passwordPolicy); js/reglas-contrasena.js las tilda al escribir -->
            <ul id="password-reglas" class="ifx-reglas" data-reglas-password>
                <li data-regla="largo">${msg("reglaPasswordLargo")}</li>
                <li data-regla="complejidad">${msg("reglaPasswordComplejidad")}</li>
                <li class="ifx-reglas__sub" data-regla="mayuscula">${msg("reglaPasswordMayuscula")}</li>
                <li class="ifx-reglas__sub" data-regla="minuscula">${msg("reglaPasswordMinuscula")}</li>
                <li class="ifx-reglas__sub" data-regla="numero">${msg("reglaPasswordNumero")}</li>
                <li class="ifx-reglas__sub" data-regla="especial">${msg("reglaPasswordEspecial")}</li>
            </ul>
        </#if>
        <@perfil.fieldError name/>
    </div>
</#macro>

<@layout.registrationLayout displayMessage=messagesPerField.exists('global') variant="page"; section>
    <#if section = "form">
        <div class="ifx-register">

            <aside class="ifx-register__aside">
                <div class="ifx-blob" aria-hidden="true"></div>
                <p class="ifx-eyebrow">${msg("registerEyebrow")}</p>
                <h2 class="ifx-title">${msg("registerAsideTitle")}</h2>
                <p class="ifx-lede">${msg("registerAsideText")}</p>
                <ol class="ifx-steps">
                    <li class="ifx-step">
                        <span class="ifx-step__num">01</span>
                        <p class="ifx-step__title">${msg("registerStep1Title")}</p>
                        <p class="ifx-step__text">${msg("registerStep1Text")}</p>
                    </li>
                    <li class="ifx-step">
                        <span class="ifx-step__num">02</span>
                        <p class="ifx-step__title">${msg("registerStep2Title")}</p>
                        <p class="ifx-step__text">${msg("registerStep2Text")}</p>
                    </li>
                    <li class="ifx-step">
                        <span class="ifx-step__num">03</span>
                        <p class="ifx-step__title">${msg("registerStep3Title")}</p>
                        <p class="ifx-step__text">${msg("registerStep3Text")}</p>
                    </li>
                </ol>
            </aside>

            <section class="ifx-register__panel">
                <p class="ifx-required-alert" data-required-banner hidden role="alert">${msg("requiredFieldsAlert")}</p>
                <h1 class="ifx-title">${msg("registerTitle")}</h1>
                <p class="ifx-hint">${msg("registerHint")}</p>

                <#if message?has_content && messagesPerField.exists('global')>
                    <div class="ifx-alert ifx-alert--${message.type}" role="alert">
                        ${kcSanitize(message.summary)?no_esc}
                    </div>
                </#if>

                <form id="kc-register-form" class="ifx-form ifx-form--compact" action="${url.registrationAction}" method="post" novalidate>

                    <#if attrs.locale?? && realm.internationalizationEnabled && locale.currentLanguageTag?has_content>
                        <input type="hidden" name="locale" value="${locale.currentLanguageTag}"/>
                    </#if>

                    <@perfil.textField name="firstName" required=true autocomplete="given-name"/>
                    <@perfil.textField name="lastName" required=true autocomplete="family-name"/>
                    <#if !realm.registrationEmailAsUsername>
                        <@perfil.textField name="username" required=true autocomplete="username"/>
                    </#if>
                    <@perfil.textField name="email" type="email" required=true autocomplete="email"/>

                    <@passwordField name="password" labelKey="password"/>
                    <@passwordField name="password-confirm" labelKey="passwordConfirm"/>

                    <@perfil.addableSelect name="departamentoResidencia" placeholderKey="seleccionaDepartamento" fallback=perfil.departamentos/>
                    <@perfil.addableSelect name="departamentosActuacion" placeholderKey="seleccionaDepartamento" fallback=perfil.departamentos/>
                    <@perfil.textField name="celular" type="tel" autocomplete="tel"/>
                    <@perfil.addableSelect name="instituciones" placeholderKey="seleccionaInstitucion" fallback=perfil.institucionesOpciones/>
                    <@perfil.selectField name="perfil" placeholderKey="seleccionaRol" fallback=perfil.rolesOpciones/>
                    <@perfil.perfilOtroField/>
                    <@perfil.camposExtra/>

                    <@registerCommons.termsAcceptance/>

                    <#if recaptchaRequired?? && (recaptchaVisible!false)>
                        <div class="g-recaptcha" data-size="compact" data-sitekey="${recaptchaSiteKey}" data-action="${recaptchaAction}"></div>
                    </#if>

                    <button class="ifx-submit ifx-submit--register" type="submit">${msg("doRegister")}</button>

                    <p class="ifx-account">${msg("alreadyHaveAccount")} <a href="${url.loginUrl}">${msg("doLogIn")}</a></p>
                </form>
            </section>

        </div>
        <script src="${url.resourcesPath}/js/addable-select.js?v=${properties.recursosVersion!'1'}" defer></script>
        <script src="${url.resourcesPath}/js/rol-otro.js?v=${properties.recursosVersion!'1'}" defer></script>
        <script src="${url.resourcesPath}/js/reglas-contrasena.js?v=${properties.recursosVersion!'1'}" defer></script>
    </#if>
</@layout.registrationLayout>
