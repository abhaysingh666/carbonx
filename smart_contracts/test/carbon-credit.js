const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("CarbonCreditToken", function () {
  async function fixture() {
    const [issuer, buyer] = await ethers.getSigners();
    const token = await ethers.deployContract("CarbonCreditToken");
    await token.waitForDeployment();
    const block = await ethers.provider.getBlock("latest");
    await token.createProject("Forest", "VCS", 10, 100, block.timestamp + 3600, "India", "Forest", "");
    return { token, issuer, buyer };
  }

  it("limits issuance to the project allocation", async function () {
    const { token, buyer } = await fixture();
    await expect(token.connect(buyer).mintCredits(1, 1)).to.be.revertedWith("Not authorized issuer");
    await token.mintCredits(1, 6);
    await expect(token.mintCredits(1, 5)).to.be.revertedWith("Credit limit exceeded");
    await expect(token.batchMintCredits(1, [buyer.address], [5])).to.be.revertedWith("Credit limit exceeded");
    expect(await token.issuedCredits(1)).to.equal(6);
  });

  it("settles a listing once", async function () {
    const { token, buyer } = await fixture();
    await token.mintCredits(1, 4);
    await token.listCredits(1, 4, 100);
    await expect(token.connect(buyer).buyCredits(1, { value: 400 }))
      .to.emit(token, "CreditsPurchased");
    expect(await token.balanceOf(buyer.address, 1)).to.equal(4);
    await expect(token.connect(buyer).buyCredits(1, { value: 400 })).to.be.revertedWith("Listing not active");
  });
});
