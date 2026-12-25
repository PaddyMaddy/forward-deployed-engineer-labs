locals {
  name  = "paddymaddy-${var.environment}"
  tiers = ["public", "app", "data"]
  # one /20 per tier and AZ: public-0, public-1, app-0, app-1, data-0, data-1
  subnets = {
    for pair in setproduct(range(length(local.tiers)), range(length(var.azs))) :
    "${local.tiers[pair[0]]}-${pair[1]}" => {
      tier = local.tiers[pair[0]]
      az   = var.azs[pair[1]]
      cidr = cidrsubnet(var.cidr, 4, pair[0] * length(var.azs) + pair[1])
    }
  }
  nat_count = var.single_nat ? 1 : length(var.azs)
}

resource "aws_vpc" "this" {
  cidr_block           = var.cidr
  enable_dns_hostnames = true
  tags                 = { Name = "${local.name}-vpc" }
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id
  tags   = { Name = "${local.name}-igw" }
}

resource "aws_subnet" "this" {
  for_each          = local.subnets
  vpc_id            = aws_vpc.this.id
  cidr_block        = each.value.cidr
  availability_zone = each.value.az
  tags              = { Name = "${local.name}-${each.key}", Tier = each.value.tier }
}

resource "aws_eip" "nat" {
  count  = local.nat_count
  domain = "vpc"
  tags   = { Name = "${local.name}-nat-${count.index}" }
}

resource "aws_nat_gateway" "this" {
  count         = local.nat_count
  allocation_id = aws_eip.nat[count.index].id
  subnet_id     = aws_subnet.this["public-${count.index}"].id
  tags          = { Name = "${local.name}-nat-${count.index}" }
  depends_on    = [aws_internet_gateway.this]
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.this.id
  }
  tags = { Name = "${local.name}-public-rt" }
}

resource "aws_route_table" "app" {
  count  = length(var.azs)
  vpc_id = aws_vpc.this.id
  route {
    cidr_block     = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.this[min(count.index, local.nat_count - 1)].id
  }
  tags = { Name = "${local.name}-app-rt-${count.index}" }
}

resource "aws_route_table" "data" { # no default route: the data tier never reaches the internet
  vpc_id = aws_vpc.this.id
  tags   = { Name = "${local.name}-data-rt" }
}

resource "aws_route_table_association" "this" {
  for_each  = local.subnets
  subnet_id = aws_subnet.this[each.key].id
  # public -> IGW table, app -> the NAT table of its AZ, data -> the table with no default route
  route_table_id = (
    each.value.tier == "public" ? aws_route_table.public.id :
    each.value.tier == "app" ? aws_route_table.app[tonumber(split("-", each.key)[1])].id :
    aws_route_table.data.id
  )
}
