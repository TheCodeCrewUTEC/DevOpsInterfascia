<#import "template.ftl" as layout>
<@layout.registrationLayout; section>
    <#if section = "header">
        <p class="ifx-eyebrow">${msg("loginEyebrow")}</p>
        <h1 class="ifx-title">${msg("emailLinkIdpTitle", idpDisplayName)}</h1>
    <#elseif section = "form">
        <p class="ifx-lede">${msg("emailLinkIdp1", idpDisplayName, brokerContext.username, realm.displayName)}</p>
        <p class="ifx-hint">${msg("emailLinkIdp2")} ${msg("emailLinkIdp3")}</p>
        <form id="kc-form-login" class="ifx-form" action="${url.loginAction}" method="post">
            <button class="ifx-submit ifx-submit--login" type="submit" name="submitAction" value="resend">${msg("emailLinkIdp4")}</button>
            <button class="ifx-link ifx-link--button" type="submit" name="submitAction" value="cancel">${msg("doCancel")}</button>
        </form>
    </#if>
</@layout.registrationLayout>
