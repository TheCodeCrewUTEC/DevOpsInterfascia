<#import "template.ftl" as layout>
<#import "perfil-campos.ftl" as perfil>

<#--
  Primer ingreso con Google: el correo ya viene verificado. Acá se piden los
  mismos datos que en el registro, sin contraseña, para poder asignar el rol.
-->
<@layout.registrationLayout displayMessage=messagesPerField.exists('global') variant="page"; section>
    <#if section = "form">
        <div class="ifx-register">
            <aside class="ifx-register__aside">
                <div class="ifx-blob" aria-hidden="true"></div>
                <p class="ifx-eyebrow">${msg("loginEyebrow")}</p>
                <h2 class="ifx-title">${msg("googlePerfilTitulo")}</h2>
                <p class="ifx-lede">${msg("googlePerfilLede")}</p>
            </aside>

            <section class="ifx-register__panel">
                <p class="ifx-required-alert" data-required-banner hidden role="alert">${msg("requiredFieldsAlert")}</p>
                <h1 class="ifx-title">${msg("googlePerfilTitulo")}</h1>
                <p class="ifx-hint">${msg("registerHint")}</p>

                <#if message?has_content && messagesPerField.exists('global')>
                    <div class="ifx-alert ifx-alert--${message.type}" role="alert">
                        ${kcSanitize(message.summary)?no_esc}
                    </div>
                </#if>

                <form id="kc-idp-review-profile-form" class="ifx-form ifx-form--compact" action="${url.loginAction}" method="post" novalidate>
                    <#if perfil.attrs.locale?? && realm.internationalizationEnabled && locale.currentLanguageTag?has_content>
                        <input type="hidden" name="locale" value="${locale.currentLanguageTag}"/>
                    </#if>
                    <#if realm.registrationEmailAsUsername>
                        <input type="hidden" name="username" value="${(perfil.attrs.email.value)!''}"/>
                    </#if>

                    <@perfil.textField name="firstName" required=true autocomplete="given-name"/>
                    <@perfil.textField name="lastName" required=true autocomplete="family-name"/>
                    <@perfil.textField name="email" type="email" required=true autocomplete="email" soloLectura=true/>

                    <@perfil.addableSelect name="departamentoResidencia" placeholderKey="seleccionaDepartamento" fallback=perfil.departamentos/>
                    <@perfil.addableSelect name="departamentosActuacion" placeholderKey="seleccionaDepartamento" fallback=perfil.departamentos/>
                    <@perfil.textField name="celular" type="tel" autocomplete="tel"/>
                    <@perfil.addableSelect name="instituciones" placeholderKey="seleccionaInstitucion" fallback=perfil.institucionesOpciones/>
                    <@perfil.selectField name="perfil" placeholderKey="seleccionaRol" fallback=perfil.rolesOpciones/>
                    <@perfil.perfilOtroField/>
                    <@perfil.camposExtra/>

                    <button class="ifx-submit ifx-submit--register" type="submit">${msg("doContinue")}</button>
                </form>
            </section>
        </div>
        <script src="${url.resourcesPath}/js/addable-select.js?v=${properties.recursosVersion!'1'}" defer></script>
        <script src="${url.resourcesPath}/js/rol-otro.js?v=${properties.recursosVersion!'1'}" defer></script>
    </#if>
</@layout.registrationLayout>
