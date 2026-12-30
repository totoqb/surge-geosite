# 把 dlc.dat_plain.yml 的每个分类写成 out/分类.txt，一行一个域名，连同子域名的前面加点。
# DOMAIN-SET 不能写正则，这类规则跳过
/^  - name:/ {
    if (file) close(file)
    gsub(/"/, "", $3)
    file = "out/" tolower($3) ".txt"
}

/^      - "/ {
    split($2, rule, /[":]+/)
    if (rule[2] == "domain") print "." rule[3] > file
    if (rule[2] == "full") print rule[3] > file
}
