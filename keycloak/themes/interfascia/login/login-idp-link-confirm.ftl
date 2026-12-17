<#import "template.ftl" as layout>
<@layout.registrationLayout displayMessage=false; section>
    <#if section = "header">
        <p class="ifx-eyebrow">${msg("loginEyebrow")}</p>
        <h1 class="ifx-title">${msg("confirmLinkIdpTitle")}</h1>
        <p class="ifx-lede">${msg("confirmLinkIdpLede", idpDisplayName)}</p>
    <#elseif section = "form">
        <form id="kc-register-form" class="ifx-form" action="${url.loginAction}" method="post">
            <button class="ifx-submit ifx-submit--login" type="submit" name="submitAction" id="linkAccount" value="linkAccount">${msg("confirmLinkIdpContinue", idpDisplayName)}</button>
            <#if !hideReviewButton?has_content>
                <button class="ifx-link ifx-link--button" type="submit" name="submitAction" id="updateProfile" value="updateProfile">${msg("confirmLinkIdpReviewProfile")}</button>
            </#if>
        </form>
    </#if>
</@layout.registrationLayout>
