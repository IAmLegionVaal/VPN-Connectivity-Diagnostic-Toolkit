# Created by Dewald. Sends only the four explicitly requested DNS queries.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}$')][string]$DomainName,
    [Parameter(Mandatory)][System.Net.IPAddress]$InternalResolver,
    [Parameter(Mandatory)][System.Net.IPAddress]$ExternalResolver,
    [ValidateSet('A','AAAA')][string]$RecordType='A',
    [switch]$Probe
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
if(!$Probe){throw 'Use -Probe to authorize DNS requests to both selected resolvers.'}
function Read-Answer {
    param([string]$Name,[string]$Server)
    try {
        $answers=@(Resolve-DnsName -Name $Name -Server $Server -Type $RecordType -DnsOnly -NoHostsFile -QuickTimeout -ErrorAction Stop |
            Where-Object { $_.Type -eq $RecordType } | ForEach-Object { $_.IPAddress } | Sort-Object -Unique)
        if($answers.Count -eq 0){return @{state='unavailable';answers=@()}}
        return @{state='answer';answers=$answers}
    } catch {
        # Distinguish NXDOMAIN from transport/provider failure; never echo raw errors.
        $id=[string]$_.FullyQualifiedErrorId
        $state=if($id -match 'DNS_ERROR_RCODE_NAME_ERROR'){ 'nxdomain' }elseif($id -match 'ERROR_TIMEOUT|DNS_ERROR_TIMEOUT'){ 'timeout' }else{ 'unavailable' }
        return @{state=$state;answers=@()}
    }
}
$row=[ordered]@{vpn_connected=$null}
foreach($label in @('apex','www')){
    $name=if($label -eq 'apex'){$DomainName}else{'www.'+$DomainName}
    $inside=Read-Answer -Name $name -Server $InternalResolver.ToString()
    $outside=Read-Answer -Name $name -Server $ExternalResolver.ToString()
    $row[$label+'_internal']=$inside.state
    $row[$label+'_external']=$outside.state
    $equal=$null
    if($inside.state -eq 'answer' -and $outside.state -eq 'answer'){
        $equal=(@(Compare-Object -ReferenceObject $inside.answers -DifferenceObject $outside.answers).Count -eq 0)
    }
    $row[$label+'_answers_equal']=$equal
}
[pscustomobject]@{schema_version=1;records=@([pscustomobject]$row)} | ConvertTo-Json -Depth 5
